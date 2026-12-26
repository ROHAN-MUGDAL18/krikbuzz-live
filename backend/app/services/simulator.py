
def acquire_simulator_lock():
    connection = engine.connect().execution_options(
        isolation_level="AUTOCOMMIT"
    )

    try:
        acquired = connection.execute(
            text("SELECT pg_try_advisory_lock(72819461)")
        ).scalar()

        if not acquired:
            connection.close()
            return None

        return connection

    except Exception:
        connection.close()
        raise


def release_simulator_lock(connection):
    try:
        connection.execute(
            text("SELECT pg_advisory_unlock(72819461)")
        )
    finally:
        connection.close()


async def run_continuous_demo_simulator():
    lock_connection = acquire_simulator_lock()

    if lock_connection is None:
        print("Another instance is already running the simulator.")
        return

    print("Continuous Krikbuzz simulator started!")

    try:
        while True:
            match_id = await asyncio.to_thread(create_demo_match)

            if not match_id:
                await asyncio.sleep(5)
                continue

            await run_demo_simulator(match_id)

            print("Preparing the next live match...")
            await asyncio.sleep(5)

    finally:
        release_simulator_lock(lock_connection)
