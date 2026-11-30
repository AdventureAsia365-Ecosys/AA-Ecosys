"""S300 lc8: CloudWatch GetMetricData inputs for the November 2026 capacity review (read-only)."""
import json, sys
START, END = "2026-11-01T00:00:00Z", "2026-12-01T00:00:00Z"
WIN = 30 * 86400
DB = [{"Name": "DBInstanceIdentifier", "Value": "aa-cis-dev-db"}]
CL = "aa-cis-dev-cluster"
SERVICES = ["aa-cis-dev-api", "aa-cis-dev-worker", "aa-cis-dev-admin", "aa-booking-dev-api", "aa-booking-dev-admin",
            "aa-crm-dev-api", "aa-crm-dev-web", "aa-tripplanner-dev-web"]
LAMBDAS = ["aa-tripplanner-dev-browse", "aa-tripplanner-dev-assembly", "aa-tripplanner-dev-jobs"]
A, B = [], []
def q(lst, qid, ns, metric, dims, stat, period=3600):
    lst.append({"Id": qid, "MetricStat": {"Metric": {"Namespace": ns, "MetricName": metric, "Dimensions": dims},
                "Period": period, "Stat": stat}, "ReturnData": True})
for qid, m, s in [("cpu_avg", "CPUUtilization", "Average"), ("cpu_max", "CPUUtilization", "Maximum"),
                  ("mem_min", "FreeableMemory", "Minimum"), ("mem_avg", "FreeableMemory", "Average"),
                  ("stor_min", "FreeStorageSpace", "Minimum"), ("conn_max", "DatabaseConnections", "Maximum"),
                  ("conn_avg", "DatabaseConnections", "Average"), ("conn_p95", "DatabaseConnections", "p95"),
                  ("riops_avg", "ReadIOPS", "Average"), ("riops_max", "ReadIOPS", "Maximum"),
                  ("wiops_avg", "WriteIOPS", "Average"), ("wiops_max", "WriteIOPS", "Maximum"),
                  ("rlat_avg", "ReadLatency", "Average"), ("rlat_max", "ReadLatency", "Maximum"),
                  ("wlat_avg", "WriteLatency", "Average"), ("wlat_max", "WriteLatency", "Maximum"),
                  ("dqd_max", "DiskQueueDepth", "Maximum"), ("credit_bal_min", "CPUCreditBalance", "Minimum"),
                  ("surplus_charged", "CPUSurplusCreditsCharged", "Sum"), ("surplus_bal_max", "CPUSurplusCreditBalance", "Maximum"),
                  ("swap_max", "SwapUsage", "Maximum"), ("txid_max", "MaximumUsedTransactionIDs", "Maximum"),
                  ("rthr_avg", "ReadThroughput", "Average"), ("wthr_avg", "WriteThroughput", "Average")]:
    q(A, qid, "AWS/RDS", m, DB, s)
for i, svc in enumerate(SERVICES):
    d = [{"Name": "ClusterName", "Value": CL}, {"Name": "ServiceName", "Value": svc}]
    for qid, m, s in [("cpu_avg", "CPUUtilization", "Average"), ("cpu_max", "CPUUtilization", "Maximum"),
                      ("mem_avg", "MemoryUtilization", "Average"), ("mem_max", "MemoryUtilization", "Maximum")]:
        q(A, f"ecs{i}_{qid}", "AWS/ECS", m, d, s)
for qid, m, s in [("w_conn_p95", "DatabaseConnections", "p95"), ("w_conn_p99", "DatabaseConnections", "p99"),
                  ("w_conn_max", "DatabaseConnections", "Maximum"), ("w_cpu_p95", "CPUUtilization", "p95"),
                  ("w_cpu_avg", "CPUUtilization", "Average"), ("w_surplus", "CPUSurplusCreditsCharged", "Sum"),
                  ("w_rlat_p95", "ReadLatency", "p95"), ("w_wlat_p95", "WriteLatency", "p95"),
                  ("w_riops_p95", "ReadIOPS", "p95"), ("w_wiops_p95", "WriteIOPS", "p95")]:
    q(B, qid, "AWS/RDS", m, DB, s, WIN)
for i, fn in enumerate(LAMBDAS):
    d = [{"Name": "FunctionName", "Value": fn}]
    for qid, m, s in [("conc", "ConcurrentExecutions", "Maximum"), ("thr", "Throttles", "Sum"), ("inv", "Invocations", "Sum"),
                      ("err", "Errors", "Sum"), ("dur_p95", "Duration", "p95")]:
        q(B, f"lam{i}_{qid}", "AWS/Lambda", m, d, s)
q(B, "lamacct_conc", "AWS/Lambda", "ConcurrentExecutions", [], "Maximum")
for name, lst in (("q1.json", A), ("q2.json", B)):
    json.dump({"MetricDataQueries": lst, "StartTime": START, "EndTime": END, "ScanBy": "TimestampAscending"}, open(name, "w"))
    print(name, len(lst))
