# Runtime integration

These are this skill's engineering rules. Version-specific observations are in
[sources.md](sources.md); inspect the selected revision instead of trusting a name.

## Reuse before regeneration

Choose the smallest sufficient implementation:

| Path | Use when | Deliver |
|---|---|---|
| Existing Shifu runtime + config | Its supported operations and transformations satisfy the requirement | Pinned runtime/image, device configuration, contracts, deployment, tests |
| Existing runtime + small adapter | Protocol access already works but normalization or northbound delivery is missing | Existing runtime plus the smallest missing adapter and integration tests |
| Custom SDK-based application | Required protocol, device semantics, or operations are not covered | Device client, capability logic, SDK integration, delivery transport, packaging, tests |

Do not assume Modbus support includes every function code, register type, byte order,
serial gateway behavior, write pattern, or desired MQTT interface. Inspect it.
One Pod may contain multiple containers. One-container and multi-container designs
are both valid; prefer the existing deployment boundary when it remains appropriate.
Avoid independent collectors fighting over the same serial connection.
Give EdgeDevice phase one owner as well. A companion publisher must not race the
existing device runtime by independently reporting a conflicting phase.
Do not require a new Dockerfile or generated source for a configuration-only solution;
identify the exact existing image and the configuration it consumes instead.

## Stable identity

Distinguish the product device ID, EdgeDevice name, workload name, and physical address.
Keep an explicit mapping; do not replace the product ID after re-detection or rebuild.
An IP address or device model alone is not a durable unique identity.
Reuse existing resources where appropriate; do not silently create duplicates.
For a new instance, use the project's naming convention and collision checks.
Do not call cloud registration APIs merely to manufacture an ID for local authoring.

## Official SDK boundary for custom applications

Use the official `Edgenesis/shifu_sdk` for Kubernetes initialization, EdgeDevice reads,
configuration loading, and health/phase integration. Reuse its supported public APIs.
Use a separate maintained protocol library and HTTP/MQTT implementation as necessary.
The SDK does not supply device-specific register semantics or the application's server.

For Python, the Agent contract checked for this package names these function APIs:

- `init()`, `get_edgedevice()`, `get_device_config()`.
- `get_device_address()`, `get_device_protocol()`.
- `load_config()`, `get_instructions()`, `get_driver_properties()`, `get_telemetries()`.
- `add_health_checker()`, `start(interval=...)`, `update_phase()`.

Verify imports and signatures in the exact installed package. Use applicable APIs,
not every function mechanically. Do not import a `DeviceShifu` class just because
an overview mentions one; inspect actual exports. Do not invent shutdown APIs.
Run a blocking SDK loop alongside, not before, the HTTP/publisher loop. Verify
thread/process shutdown behavior and the actual image entrypoint.
Do not swallow initialization/configuration failure and silently run unmanaged.
A deliberately supported simulator mode must be opt-in, clearly labeled, and absent
from the real-device deployment defaults.

Pin an inspectable SDK revision and tested dependency versions. Preserve an existing
working lockfile. The checked Agent baseline uses `v0.0.1` and
`kubernetes==28.1.0`; see Agent compatibility before changing those in that pipeline.
Outside that pipeline, use a reviewed compatible set, not an assumed latest version.
A language supported by the SDK is not automatically supported by an external builder.

## Configuration and Kubernetes resources

Use the installed CRD/schema as the authority. The checked Shifu API is
`shifu.edgenesis.io/v1alpha1`, resource `edgedevices`.
Verify accepted fields and protocol values; do not invent new CRD fields or enums.

For the SDK deployment, explicitly configure:

```text
EDGEDEVICE_NAME=<paired EdgeDevice metadata.name>
EDGEDEVICE_NAMESPACE=<paired EdgeDevice metadata.namespace>
SHIFU_API_GROUP=shifu.edgenesis.io
SHIFU_API_VERSION=v1alpha1
SHIFU_API_PLURAL=edgedevices
```

The checked convention places EdgeDevice in `devices` and workloads in `deviceshifu`.
Respect an existing installation rather than silently relocating its resources.
Mount configuration read-only at `/etc/edgedevice/config`; sections include
`driverProperties`, `instructions`, and `telemetries`. Use the selected runtime's
actual expected structure. An API that loads config does not prove hot reload exists.
Document whether configuration changes require a rollout and test that behavior.

For a new application, provide a concrete set or deterministic renderer for:
EdgeDevice, ConfigMap, Deployment, required Secret references, ServiceAccount/RBAC,
and Service only when an interface requires it. Do not put executable code in ConfigMaps.
Match selectors, ports, env values, volumes, and referenced object names.
A namespaced RoleBinding for EdgeDevice access may need to refer to a ServiceAccount
in the workload namespace; validate the subject namespace explicitly.
Reuse pre-provisioned accounts where appropriate. Never default to cluster-admin.
Do not install/upgrade cluster-wide CRDs or grant new broad permissions without consent.

Use readiness and resource requests/limits appropriate to actual workload behavior.
For exclusive physical connections, use one I/O owner and a deployment strategy that
prevents simultaneous old/new owners; `replicas: 1` alone does not prevent surge Pods.
Document and test the update strategy. Add node affinity/selection when local hardware
requires it; a `/dev` path on another node need not refer to the same device.
Prefer narrow hardware mounts and required group permissions. Broader host mounts or
privileged mode require a documented need and approval, not convenience.
Protect the supported non-root runtime; do not blindly copy root-only serial examples.
Do not expose arbitrary shell, register-write, or unauthenticated public control APIs.

## Health: three separate signals

| Signal | Meaning | Evidence |
|---|---|---|
| Process liveness | The adapter's event loop/process is functioning | Local loop/process check |
| Device availability | Required device I/O can currently succeed | Bounded I/O or freshness-bounded shared sample |
| Delivery health | The northbound path is delivering under its contract | Broker/API observations, queue state, acknowledgments |

Use the selected SDK's actual phase enum. Define the mapping from startup, successful
I/O, timeout, stale data, and recovery to `Pending`, `Running`, `Failed`, or `Unknown`.
Do not create new values in the CRD. Retain finer diagnostic detail separately.
Broker failure must not be reported as physical device failure without distinction.
Avoid liveness checks that restart the adapter merely because a device is offline.
Readiness may include delivery dependencies when required; state the policy.
A stored phase is not a heartbeat. If the adapter stops, its last reported phase may
remain unchanged; do not promise offline detection without a verified stale-report mechanism.

For serial or passive-listening devices, share one reader/cache across health and data
handlers. Define a monotonic freshness limit. Do not open a second serial reader or
send an active probe in a passive-only contract. Stale samples are not healthy readings.
Do not refresh `observed_at` just because the same cached value was published again.

## Persisted phase is the integration gate

Inspect whether the installed CRD enables the `/status` subresource and how the
selected SDK writes phase. Match RBAC to the actual calls.
An SDK return value or log line is insufficient: read back the real EdgeDevice after
healthy, failed, and recovery observations. Confirm the intended value persisted.
The inspected Python SDK path performs a whole-resource update; verify compatibility
with the installed CRD rather than assuming the update is effective.
If incompatible, report the exact SDK/CRD/RBAC mismatch. Use an approved compatible
version or separately scoped SDK fix; do not silently replace the SDK with a second
handwritten Kubernetes client, patch the cluster globally, or claim success.
