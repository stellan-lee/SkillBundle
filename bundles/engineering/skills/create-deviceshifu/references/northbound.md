# Northbound contracts

Read the common rules and the selected mode; do not implement all modes by default.
An existing user/customer contract takes precedence over this skill's example schema.
Do not invent a universal Shifu message standard from this document.

## Common rules

Expose business capabilities, not just protocol operations. Keep names, types, units,
errors, access modes, and schemas consistent across code, metadata, tests, and docs.
Keep one authoritative definition or add executable parity tests for duplicated artifacts.
Separate the logical capability model from HTTP methods or MQTT delivery details.
Stable device identity belongs in both routing/metadata and message validation as needed.
Keep raw/debug operations out of primary customer scope unless explicitly requested.

## HTTP mode

Provide `capabilities.yaml` and an OpenAPI document matching the actual routes, methods,
request/response bodies, media types, and errors. Prefer the repository's supported
OpenAPI version; the checked Shifu Agent contract requires OpenAPI 3.1 YAML.
Preserve an existing supported API instead of renaming it for style.

For the checked HTTP capability shape:

```yaml
capabilities:
  - name: read_active_power
    method: GET
    path: /active-power
    type: read
    access_mode: readonly
    category: primary
    description: Read the device's active power in watts.
```

This is an illustrative metadata entry, not evidence that any device has this capability.
Use unique capability names and method/path pairs. Cover every intended HTTP endpoint.
Mark diagnostics/health as advanced; at least one requested user ability must be primary.
Control entries require `access_mode: controllable`, a concrete request schema, and
server-side validation. HTTP verbs alone do not determine physical side effects.
For Agent UI compatibility, follow its supported scalar field/schema restrictions;
for standalone consumers, follow their actual schema needs instead.
Do not add pretend health/device values to make API tests pass.
Test real application routes against the contract, including invalid input and errors.
Keep process liveness distinct from a device status endpoint.
Enforce authentication/authorization at the documented boundary; a schema is not access control.

## Publishing mode (MQTT or another requested sink)

Specify the destination/transport, authentication references, TLS verification, topic(s),
payload schema, publication trigger/interval, queue policy, reconnect behavior, retained
message policy, and the meaning of delivery evidence. Bound buffers and resource use.
Load endpoint, credentials, topic, and interval from configuration, not generated source.
Do not request credentials when a valid existing Secret reference is sufficient.
For WSS, include the broker's actual WebSocket path and TLS server name; port 443 alone
is not evidence that a plain TCP MQTT connection or an arbitrary WSS path will work.
Do not disable certificate verification to make a connection succeed.

A publisher-only deviceShifu still binds EdgeDevice and reports health through the SDK.
It does not need HTTP endpoints, fake method/path entries, or an HTTP Service.
Use a publishing-specific capability description or the existing consumer registry;
HTTP-only fields are not a universal capability format.
If an external bundle validator requires incompatible HTTP-shaped metadata, surface
that compatibility blocker rather than inventing dummy endpoints.

The example below preserves the user's previously supplied telemetry envelope. Adopt it
only when requested or accepted as the project's contract. It is not an upstream-wide
Shifu requirement. Example data is synthetic, not a live observation.

```json
{
  "schema_version": "1",
  "device_id": "dev_meter_01",
  "device_name": "site-meter",
  "status": "ok",
  "error_code": "",
  "published_at": "2026-09-19T08:30:25Z",
  "capabilities": [
    {
      "capability": "active_power_w",
      "value": 4215,
      "unit": "W",
      "status": "ok",
      "error_code": "",
      "observed_at": "2026-09-19T08:30:24Z"
    }
  ]
}
```

When using this envelope, preserve string `schema_version`, field names, numeric value
semantics, and units. `observed_at` is observation time, not republish time.
`published_at` must have a documented generation/send-time meaning; it cannot be
retroactively treated as a broker-confirmed receipt timestamp inside the same payload.
The success example does not define error enums, nullability, partial-failure rules,
or whether a never-observed value may omit its timestamp. Define and validate those
against the consumer contract before implementing failure messages; do not invent
compatible-looking additions. If the customer contract is incomplete, keep success
behavior and failure handling explicitly scoped and report the unresolved schema item.

Broker authentication or PUBACK alone does not demonstrate an end consumer received,
parsed, or used the message. During an authorized integration test, subscribe through
an actual client and compare the received payload with the fixture/device observation.
Do not promise buffering, persistence, or no data loss unless implemented and tested.
Test reconnect and queue overflow; preserve original observation timestamps on replay.

## MQTT control (only when requested)

Telemetry publishing and command subscription are separate requirements.
Keep command and telemetry topics distinct. Match command/result schema to the consumer;
do not silently extend the telemetry envelope to carry commands.
Require a target device identity, command/request ID, capability, validated parameters,
and an expiry/replay policy. Reject malformed, expired, wrong-device, and unauthorized
commands before physical I/O. Prevent a retained command from being replayed on reconnect.
Test duplicate delivery and conflicting payloads for one command ID.
State how deduplication behaves across process restarts and how ambiguous outcomes are
reported. Use the control outcome distinctions in [protocol-and-control.md](protocol-and-control.md).
Broker ACLs and application checks must agree on which client can control which device.
Live command publications are live actuation attempts and require explicit authorization.
