#!/usr/bin/env python3
from pathlib import Path

p = Path("app/routers/auth_routes.py")
t = p.read_text(encoding="utf-8")

# OAuth endpoints to insert
oauth_code = '''

@router.get("/oauth/{provider}/login", include_in_schema=False)
@limiter.limit("5/minute")
async def oauth_provider_login(provider: str) -> RedirectResponse:
    try:
        authorize_url, state = build_authorize_url(provider)
    except OAuthError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    redirect_response = RedirectResponse(authorize_url, status_code=status.HTTP_302_FOUND)
    redirect_response.set_cookie(
        key="oauth_state",
        value=state,
        httponly=True,
        samesite="lax",
        max_age=600,
        path="/",
    )
    return redirect_response


@router.get("/oauth/{provider}/callback", include_in_schema=False)
async def oauth_provider_callback(
    provider: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> JSONResponse:
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"OAuth provider error: {error}")
    if not code or not state:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing OAuth code or state.")

    state_cookie = request.cookies.get("oauth_state")
    if not state_cookie or state_cookie != state:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OAuth state.")

    try:
        client = get_http_client()
        token_response = await exchange_code_for_access_token(provider, code, None, client)
        provider_access_token = token_response.get("access_token")
        if not provider_access_token:
            raise OAuthError("OAuth provider response was missing an access token.")
        profile = await fetch_oauth_user_info(provider, provider_access_token, client)
    except OAuthError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except Exception as exc:
        log_exception_one_line("oauth_provider_callback failed", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="OAuth login failed. Please try again.")

    email = profile.get("email")
    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OAuth login did not return an email.")
    email = email.lower().strip()

    from app.core.client_ip import get_client_ip_and_country
    ip, detected_country = await get_client_ip_and_country(request)
    ua = request.headers.get("User-Agent", "")
    device = _infer_device_type(ua)
    login_method = provider.lower()

    try:
        db_user = await user_repo.get_user_by_email(db, email)
        if db_user:
            if db_user.status == "inactive":
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Your account has been deactivated. Please contact your administrator.")

            db_user = await user_repo.update_user_last_login(db, db_user, status="active")
            previous_sessions = await auth_repo.get_active_user_sessions(db, db_user.id)
            previous_device_info = None
            if previous_sessions:
                await auth_repo.close_previous_sessions(db, previous_sessions)
                most_recent = max(previous_sessions, key=lambda s: s.logged_in_at)
                previous_device_info = {
                    "device_type": most_recent.device_type,
                    "ip_address": most_recent.ip_address,
                    "logged_in_at": most_recent.logged_in_at.isoformat() if most_recent.logged_in_at else None,
                    "session_duration_sec": most_recent.session_duration_sec,
                }

            jwt_expires_at = datetime.now(timezone.utc).replace(second=0, microsecond=0)
            jwt_expires_at = jwt_expires_at + timedelta(minutes=settings.access_token_expire_minutes)
            session = UserSession(
                user_id=db_user.id,
                org_id=db_user.org_id,
                jwt_expires_at=jwt_expires_at,
                ip_address=ip,
                country=detected_country,
                user_agent=ua,
                device_type=device,
                login_method=login_method,
                login_status="success",
            )
            await auth_repo.create_user_session(db, session=session)
            token = create_access_token({"sub": str(db_user.id), "sid": str(session.id)})
            try:
                await redis_service.set_session_id(str(db_user.id), str(session.id), settings.access_token_expire_minutes * 60)
                token_data = {"access_token": token, "token_type": "bearer", "sid": str(session.id)}
                await redis_service.store_token(str(db_user.id), token_data, settings.access_token_expire_minutes)
            except Exception as e:
                logger.warning("Redis session store unavailable for OAuth user %s: %s", db_user.id, e)

            response_payload = LoginResponse(
                access_token=token,
                token_type="bearer",
                id=db_user.id,
                role=db_user.role,
                full_name=db_user.full_name,
                email=db_user.email,
                country=db_user.region,
                color_code=db_user.color_code,
                previous_session_logged_out=previous_device_info,
                user_type="regular",
                org_id=str(db_user.org_id) if db_user.org_id else None,
            ).model_dump()
        else:
            candidate = await candidate_repo.get_candidate_user_by_email(db, email)
            if not candidate:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No account found for this OAuth email address.")
            if candidate.status == "inactive":
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Candidate account is inactive.")
            token = create_access_token({"sub": str(candidate.id)})
            candidate = await candidate_repo.update_candidate_last_login(db, candidate)
            response_payload = LoginResponse(
                access_token=token,
                token_type="bearer",
                id=candidate.id,
                role=candidate.role,
                full_name=candidate.full_name,
                email=candidate.email,
                country=None,
                color_code=None,
                previous_session_logged_out=None,
                user_type="candidate",
                org_id=str(candidate.org_id) if candidate.org_id else None,
            ).model_dump()

        response = JSONResponse(content=response_payload)
        response.set_cookie(
            key="access_token",
            value=response_payload["access_token"],
            max_age=settings.access_token_expire_minutes * 60,
            httponly=False,
            samesite="lax",
            path="/",
        )
        response.delete_cookie("oauth_state", path="/")
        return response
    except HTTPException:
        raise
    except Exception as exc:
        log_exception_one_line("oauth_provider_callback failed", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="OAuth login failed. Please try again.")

'''

needle = "#This is the Signup route"
if needle not in t:
    raise SystemExit("Marker not found")

t = t.replace(needle, oauth_code + "\n" + needle, 1)
p.write_text(t, encoding="utf-8")
print("✓ OAuth routes inserted successfully")
