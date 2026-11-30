"""S299 AA-1197: from the CIS task role, assume the two new read-only cost roles and read one month.

Read only: sts:AssumeRole + ce:GetCostAndUsage (MONTHLY, November 2026) per role, plus one
invoicing:ListInvoiceSummaries on acc1 if the container's botocore knows the client. Prints OK/FAIL, the total
and the error code only: never an account ID or ARN. About 2 Cost Explorer requests (0.02 USD).
"""
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError

ROLES = [
    ("llm_serving", "BEDROCK_ACCT_PAYER", "AA1-CostExplorer-Reader", "aa1197-cost-reader-acc1"),
    ("management", "AWS_MGMT_ACCOUNT_ID", "AA4-CostExplorer-Reader", "aa1197-cost-reader-mgmt"),
]


def session_for(account, role, external_id):
    creds = boto3.client("sts").assume_role(
        RoleArn=f"arn:aws:iam::{account}:role/{role}", RoleSessionName="aa1197-verify", ExternalId=external_id
    )["Credentials"]
    return boto3.Session(
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
    )


def main():
    for key, env, role, ext in ROLES:
        account = os.environ.get(env, "").strip()
        if not account:
            print(f"{key}: SKIP (env {env} not set in the container)")
            continue
        try:
            sess = session_for(account, role, ext)
            print(f"{key}: assume OK")
        except (ClientError, BotoCoreError) as exc:
            code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
            print(f"{key}: assume FAIL {code}")
            continue
        try:
            resp = sess.client("ce", region_name="us-east-1").get_cost_and_usage(
                TimePeriod={"Start": "2026-11-01", "End": "2026-11-30"},
                Granularity="MONTHLY",
                Metrics=["UnblendedCost"],
            )
            r = resp["ResultsByTime"][0]
            print(f"{key}: ce OK total={float(r['Total']['UnblendedCost']['Amount']):.2f} USD estimated={r.get('Estimated')}")
        except (ClientError, BotoCoreError) as exc:
            code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
            print(f"{key}: ce FAIL {code}")
        if key == "llm_serving":
            try:
                inv = sess.client("invoicing", region_name="us-east-1").list_invoice_summaries(
                    Selector={"ResourceType": "ACCOUNT_ID", "Value": account},
                    Filter={"BillingPeriod": {"Month": 10, "Year": 2026}},
                )
                print(f"{key}: invoicing OK summaries={len(inv.get('InvoiceSummaries', []))}")
            except (ClientError, BotoCoreError) as exc:
                code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
                print(f"{key}: invoicing FAIL {code}")
            except Exception as exc:  # unknown service in an old botocore
                print(f"{key}: invoicing SKIP ({type(exc).__name__})")


main()
