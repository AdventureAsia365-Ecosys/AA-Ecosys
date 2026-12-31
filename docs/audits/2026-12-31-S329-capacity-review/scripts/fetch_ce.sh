#!/usr/bin/env bash
# S329: the three Cost Explorer requests of this review (0.03 USD), read only. Usage: fetch_ce.sh <raw dir>
set -euo pipefail
cd "$1"
ce() { local n=$1; shift; aws ce get-cost-and-usage "$@" --metrics UnblendedCost --profile aa365-sso --region us-east-1 --output json > "ce_$n.json"; }
ce app --time-period Start=2026-11-01,End=2027-01-01 --granularity MONTHLY --group-by Type=TAG,Key=App Type=DIMENSION,Key=SERVICE
ce day --time-period Start=2026-12-01,End=2026-12-31 --granularity DAILY --group-by Type=DIMENSION,Key=SERVICE
ce ut --time-period Start=2026-11-01,End=2027-01-01 --granularity MONTHLY --group-by Type=DIMENSION,Key=SERVICE Type=DIMENSION,Key=USAGE_TYPE --filter '{"Dimensions":{"Key":"SERVICE","Values":["Amazon Relational Database Service","AWS WAF","Amazon Cognito","AmazonCloudWatch","Amazon Elastic Container Service"]}}'
