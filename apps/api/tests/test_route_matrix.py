from themis.core.config import Settings
from themis.core.main import create_app


def test_dike_method_route_inventory_and_error_contract() -> None:
    settings = Settings.load(
        "themis_app", {"THEMIS_MODE": "dev", "DB_HOST": "db", "DB_PASSWORD": "not-used"}
    )
    app = create_app(settings)
    matrix = {
        ("GET", "/v1/health"): "public",
        ("POST", "/v1/auth/invitations/accept"): "origin+invitation",
        ("POST", "/v1/auth/login"): "origin+credentials",
        ("GET", "/v1/auth/me"): "authenticated:self",
        ("DELETE", "/v1/auth/me"): "authenticated:self+csrf+confirmation",
        ("POST", "/v1/auth/logout"): "authenticated:self+csrf",
        ("GET", "/v1/admin/audit-events"): "role:auditor",
        ("GET", "/v1/companies"): "public",
        ("GET", "/v1/companies/{company_id}"): "public",
        ("GET", "/v1/admin/sources"): "role:data_admin",
        ("POST", "/v1/admin/sources"): "role:data_admin+csrf",
        ("GET", "/v1/admin/imports"): "role:data_admin",
        ("POST", "/v1/admin/imports"): "role:data_admin+csrf",
        ("GET", "/v1/admin/imports/{import_id}"): "role:data_admin",
        ("GET", "/v1/admin/imports/{import_id}/errors"): "role:data_admin",
        ("GET", "/v1/cases"): "role:worker+owner",
        ("POST", "/v1/cases"): "role:worker+csrf",
        ("GET", "/v1/cases/{case_id}"): "role:worker+owner",
        ("PATCH", "/v1/cases/{case_id}"): "role:worker+owner+csrf",
        ("DELETE", "/v1/cases/{case_id}"): "role:worker+owner+csrf+confirmation",
        ("GET", "/v1/cases/{case_id}/obligations"): "role:worker+owner",
        ("POST", "/v1/cases/{case_id}/obligations"): "role:worker+owner+csrf",
        ("PATCH", "/v1/cases/{case_id}/obligations/{obligation_id}"): "role:worker+owner+csrf",
        ("DELETE", "/v1/cases/{case_id}/obligations/{obligation_id}"): "role:worker+owner+csrf",
        ("GET", "/v1/cases/{case_id}/payments"): "role:worker+owner",
        ("POST", "/v1/cases/{case_id}/payments"): "role:worker+owner+csrf",
        ("PATCH", "/v1/cases/{case_id}/payments/{payment_id}"): "role:worker+owner+csrf",
        ("POST", "/v1/cases/{case_id}/payments/{payment_id}/void"): "role:worker+owner+csrf",
        ("PUT", "/v1/cases/{case_id}/payments/{payment_id}/allocations"): "role:worker+owner+csrf",
        # HER-06 channel A: anonymous research routes, same origin, own OpenAPI tag.
        ("POST", "/v1/research/s0/opening"): "anonymous+origin",
        ("POST", "/v1/research/s0/events"): "anonymous+origin",
        ("POST", "/v1/research/s0/submissions"): "anonymous+origin",
        ("POST", "/v1/research/s0/withdrawals"): "anonymous+origin",  # MNE-11 (ADR-0026)
        # ADR-0027 D27-04: status of an earlier submission (REC-01, 024-F.28).
        ("POST", "/v1/research/s0/submissions/status"): "anonymous+origin",
    }
    for collection in ("work-periods", "affiliation-periods"):
        path = f"/v1/cases/{{case_id}}/{collection}"
        matrix["GET", path] = "role:worker+owner"
        matrix["POST", path] = "role:worker+owner+csrf"
        matrix["PATCH", f"{path}/{{period_id}}"] = "role:worker+owner+csrf"
        matrix["DELETE", f"{path}/{{period_id}}"] = "role:worker+owner+csrf"
    schema = app.openapi()
    assert {
        (method.upper(), path)
        for path, operations in schema["paths"].items()
        for method in operations
    } == set(matrix)
    error = schema["paths"]["/v1/auth/me"]["get"]["responses"]["401"]
    assert set(error["content"]) == {"application/problem+json"}
