import sys
import os
import requests
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from logging_middleware import Log
from logging_middleware import init as log_init

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJNYXBDbGFpbXMiOnsiYXVkIjoiaHR0cDovLzIwLjI0NC41Ni4xNDQvZXZhbHVhdGlvbi1zZXJ2aWNlIiwiZW1haWwiOiJwcmF0aGVlcC5hZDIzQGJpdHNhdGh5LmFjLmluIiwiZXhwIjoxNzc4MjM3Nzg4LCJpYXQiOjE3NzgyMzY4ODgsImlzcyI6IkFmZm9yZCBNZWRpY2FsIFRlY2hub2xvZ2llcyBQcml2YXRlIExpbWl0ZWQiLCJqdGkiOiI2NzRiYzg0Ny02ODFlLTQ2ZGEtOGI0My0xMjhlNGFkOTEwZDUiLCJsb2NhbGUiOiJlbi1JTiIsIm5hbWUiOiJwcmF0aGVlcC5zIiwic3ViIjoiOGEwYTQ1YjItMTU1OC00YzkyLTgzY2QtNjhmY2I2YTA3ZTA5In0sImVtYWlsIjoicHJhdGhlZXAuYWQyM0BiaXRzYXRoeS5hYy5pbiIsIm5hbWUiOiJwcmF0aGVlcC5zIiwicm9sbE5vIjoiNzM3NjIzMmFkMjE2IiwiYWNjZXNzQ29kZSI6InVLYUpmbSIsImNsaWVudElEIjoiOGEwYTQ1YjItMTU1OC00YzkyLTgzY2QtNjhmY2I2YTA3ZTA5IiwiY2xpZW50U2VjcmV0IjoicXRQQ2pBR2JHTXNQYUF2VSJ9.NISGFNGEB5PNxLXLoA0GMsn1JtlMYN6VK7zcY8CM1UA"

log_init(TOKEN)

BASE_URL = "http://4.224.186.213/evaluation-service"

bearer = "Bearer " + TOKEN

AUTH_HEADERS = {}
AUTH_HEADERS["Authorization"] = bearer
AUTH_HEADERS["Content-Type"] = "application/json"

app = FastAPI(title="vehicle scheduler")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def fetch_depots():

    Log("backend","info ", "service", "fetching depots")

    url = BASE_URL + "/depots"

    try:

        resp = requests.get(
            url,
            headers=AUTH_HEADERS,
            timeout=8
        )

        status = resp.status_code

        if status != 200:

            Log(
                "backend",
                "error",
                "service",
                "depots api gave " + str(status)
            )

            raise HTTPException(
                status_code=502,
                detail="failed to fetch depots"
            )

        data = resp.json()

        depot_list = data["depots"]

        total = len(depot_list)

        Log(
            "backend",
            "debug",
            "service",
            "got " + str(total) + " depots"
        )

        return depot_list

    except HTTPException:
        raise

    except Exception as err:

        e = str(err)

        Log(
            "backend",
            "fatal",
            "service",
            "crashed in fetch_depots: " + e
        )

        raise HTTPException(
            status_code=500,
            detail="something went wrong fetching depots"
        )


@app.get("/")
def root():

    result = {}

    result["service"] = "vehicle maintenance scheduler"
    result["status"] = "running"

    return result


def fetch_vehicles():

    Log("backend", "info", "service", "fetching vehicles")

    url = BASE_URL + "/vehicles"

    try:

        resp = requests.get(
            url,
            headers=AUTH_HEADERS,
            timeout=8
        )

        status = resp.status_code

        if status != 200:

            Log(
                "backend",
                "error",
                "service",
                "vehicles api gave " + str(status)
            )

            raise HTTPException(
                status_code=502,
                detail="failed to fetch vehicles"
            )

        data = resp.json()

        vehicle_list = data["vehicles"]

        total = len(vehicle_list)

        Log(
            "backend",
            "debug",
            "service",
            "got " + str(total) + " vehicles"
        )

        return vehicle_list

    except HTTPException:
        raise

    except Exception as err:

        e = str(err)

        Log(
            "backend",
            "fatal",
            "service",
            "crashed in fetch_vehicles: " + e
        )

        raise HTTPException(
            status_code=500,
            detail="something went wrong fetching vehicles"
        )


def knapsack(capacity, tasks):

    if not tasks:
        return 0, []

    if capacity <= 0:
        return 0, []

    n = len(tasks)

    dp = []

    for i in range(n + 1):

        row = []

        for w in range(capacity + 1):
            row.append(0)

        dp.append(row)

    for i in range(1, n + 1):

        current = tasks[i - 1]

        dur = current["Duration"]
        impact = current["Impact"]

        for w in range(capacity + 1):

            dp[i][w] = dp[i - 1][w]

            if dur <= w:

                new_val = dp[i - 1][w - dur] + impact

                if new_val > dp[i][w]:
                    dp[i][w] = new_val

    picked = []

    w = capacity

    for i in range(n, 0, -1):

        check = dp[i][w] != dp[i - 1][w]

        if check:

            task_id = tasks[i - 1]["TaskID"]

            task_dur = tasks[i - 1]["Duration"]

            picked.append(task_id)

            w = w - task_dur

    best = dp[n][capacity]

    return best, picked


@app.get("/health")
def health():

    Log("backend", "debug", "route", "health check")

    res = {}

    res["status"] = "ok"

    return res


@app.get("/schedule")
def get_schedule():

    Log("backend", "info", "route", "schedule endpoint hit")

    depots = fetch_depots()

    vehicles = fetch_vehicles()

    depot_count = len(depots)

    Log(
        "backend",
        "debug",
        "route",
        "running knapsack for " + str(depot_count) + " depots"
    )

    results = []

    for depot in depots:

        depot_id = depot["ID"]

        capacity = depot["MechanicHours"]

        max_impact, selected_tasks = knapsack(capacity, vehicles)

        task_count = len(selected_tasks)

        log_msg = (
            "depot "
            + str(depot_id)
            + " impact="
            + str(max_impact)
            + " tasks="
            + str(task_count)
        )

        Log("backend", "info", "domain", log_msg)

        one_result = {}

        one_result["depotID"] = depot_id
        one_result["mechanicHours"] = capacity
        one_result["totalImpact"] = max_impact
        one_result["selectedTasks"] = selected_tasks
        one_result["taskCount"] = task_count

        results.append(one_result)

    Log("backend", "info", "route", "all done")

    final = {}

    final["depots"] = results

    return final