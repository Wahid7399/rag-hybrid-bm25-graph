# Zero Trust Security & Identity Management

## Zero Trust Principles
Zero Trust Architecture (ZTA) replaces perimeter-based "castle-and-moat" security with the principle of **"Never Trust, Always Verify."** Every network request—whether external or internal east-west traffic between Kubernetes microservices—must be authenticated, authorized, and encrypted.

## Mutual TLS (mTLS) & Service Identity
In traditional TLS, only the server presents a certificate. In **mTLS**, both client and server verify each other's X.509 certificates, often issued automatically via SPIFFE/SPIRE or **Istio** service mesh control planes with short-lived rotation (e.g., every 24 hours).

## Authentication & Authorization
- **OAuth 2.0 & OpenID Connect (OIDC)**: Industry standards for delegated authorization and federated user identity using JSON Web Tokens (JWTs).
- **RBAC (Role-Based Access Control)**: Assigns permissions to static roles (e.g., `admin`, `analyst`, `viewer`).
- **ABAC (Attribute-Based Access Control)**: Evaluates dynamic policies based on user department, device posture, IP geolocation, and data classification.

## Secrets Management
Hardcoding API keys or database credentials in source code is a critical vulnerability. Enterprise platforms use **HashiCorp Vault** or cloud KMS services to store secrets encrypted at rest, issue dynamic short-lived database credentials, and audit every secret access event.
