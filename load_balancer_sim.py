import asyncio
import random
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

class Server:
    def __init__(self, server_id, max_capacity):
        self.server_id = server_id
        self.max_capacity = max_capacity
        self.active_connections = 0

    @property
    def cpu_load_percentage(self):
        return (self.active_connections / self.max_capacity) * 100

    @property
    def is_full(self):
        return self.active_connections >= self.max_capacity

    async def handle_request(self, req_id, process_time):
        self.active_connections += 1

        load = self.cpu_load_percentage
        logging.info(f"[Server {self.server_id}] Started Request {req_id}. Active: {self.active_connections}/{self.max_capacity}. Load: {load:.1f}%")

        if load >= 80.0:
            logging.warning(f"[ALERT] Server {self.server_id} is approaching (or at) 100% CPU load! (Current load: {load:.1f}%)")

        await asyncio.sleep(process_time)

        self.active_connections -= 1
        logging.info(f"[Server {self.server_id}] Finished Request {req_id}. Active: {self.active_connections}/{self.max_capacity}.")

class LoadBalancer:
    def __init__(self, servers):
        self.servers = servers

    async def get_least_connections_server(self):
        # Implement Least Connections algorithm, respecting capacity limit
        while True:
            available_servers = [s for s in self.servers if not s.is_full]
            if available_servers:
                return min(available_servers, key=lambda s: s.active_connections)
            # If all servers are full, wait a bit before trying again
            await asyncio.sleep(0.05)

    async def route_request(self, req_id, process_time):
        # Wait for a server to become available and use the least loaded one
        server = await self.get_least_connections_server()
        logging.info(f"[LoadBalancer] Routing Request {req_id} to Server {server.server_id}")
        await server.handle_request(req_id, process_time)

async def main():
    # 3 backend servers, each with a capacity limit of 10
    servers = [Server(i, max_capacity=10) for i in range(1, 4)]
    lb = LoadBalancer(servers)

    # 50 concurrent requests with random processing times
    async def make_request(req_id):
        process_time = random.uniform(0.1, 2.0)
        # Random initial delay to simulate incoming traffic over time
        await asyncio.sleep(random.uniform(0, 0.5))
        await lb.route_request(req_id, process_time)

    tasks = [asyncio.create_task(make_request(req_id)) for req_id in range(1, 51)]
    await asyncio.gather(*tasks)

    logging.info("Simulation completed.")

if __name__ == '__main__':
    asyncio.run(main())
