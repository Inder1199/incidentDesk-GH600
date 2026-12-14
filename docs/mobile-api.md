# Mobile API (`/mobile/v1`)

**Draft contract:** the current `main` branch does not mount these routes. This document turns the examples in issues
[#41](https://github.com/Inder1199/incidentDesk-GH600/issues/41), [#42](https://github.com/Inder1199/incidentDesk-GH600/issues/42),
and [#43](https://github.com/Inder1199/incidentDesk-GH600/issues/43) into a proposed contract. Details not specified by
those issues are marked **TBD** and need to be settled when the endpoints are implemented.

All paths below are relative to the service origin. Requests and successful responses use JSON. Timestamps are ISO 8601
UTC strings, for example `2026-10-13T19:00:00Z`.

Authentication requirements are **TBD**. Do not assume these endpoints are public.

## List incidents

`GET /mobile/v1/incidents`

Returns active (not resolved) incidents, newest first, with 20 items per page.

| Query parameter | Type | Description |
| --- | --- | --- |
| `page` | positive integer | **Proposed:** 1-based page number; defaults to `1`. The issue examples imply pagination but do not specify this parameter. |

```http
GET /mobile/v1/incidents?page=1
```

`200 OK`:

```json
{
  "items": [
    {
      "key": "INC-4821",
      "title": "Login fails for some customers",
      "service": "login-service",
      "priority": "P1",
      "status": "acknowledged",
      "opened_at": "2026-10-13T19:00:00Z"
    }
  ],
  "next_page": 2
}
```

Each item has the fields shown above. `next_page` is the next page number, or `null` when there are no more pages.

**Errors:** invalid `page` handling and its response body are **TBD**. Issue #41 does not specify other error cases.

## Get an incident and its timeline

`GET /mobile/v1/incidents/{key}`

Returns one incident with its timeline in oldest-first order.

```http
GET /mobile/v1/incidents/INC-4821
```

`200 OK`:

```json
{
  "key": "INC-4821",
  "title": "Login fails for some customers",
  "service": "login-service",
  "priority": "P1",
  "status": "acknowledged",
  "opened_at": "2026-10-13T19:00:00Z",
  "timeline": [
    {
      "at": "2026-10-13T19:00:00Z",
      "kind": "opened",
      "note": ""
    }
  ]
}
```

An unknown key returns `404 Not Found`:

```json
{"error": "not_found"}
```

## List alert subscriptions

`GET /mobile/v1/subscriptions?engineer=a.reyes`

Returns the subscriptions for the specified engineer. The response is **proposed** as a JSON array:

```json
[
  {
    "id": "sub_123",
    "engineer": "a.reyes",
    "services": ["login-service"],
    "min_priority": "P2"
  }
]
```

The response shape, subscription ID type, ordering, and behavior for an unknown engineer are **TBD**; issue #43 only
specifies that the endpoint lists subscriptions for an engineer.

**Errors:** missing or invalid `engineer` handling and response bodies are **TBD**.

## Create an alert subscription

`POST /mobile/v1/subscriptions`

Request body:

```json
{
  "engineer": "a.reyes",
  "services": ["login-service"],
  "min_priority": "P2"
}
```

On success, returns `201 Created` with the stored subscription, including its new `id`:

```json
{
  "id": "sub_123",
  "engineer": "a.reyes",
  "services": ["login-service"],
  "min_priority": "P2"
}
```

The example ID is illustrative; its type and format are **TBD**.

An unknown service returns `422 Unprocessable Entity`. The response body is **TBD**; issue #43 specifies the status
but not the error shape. Other validation errors, including invalid priorities or service lists, are also **TBD**.

## Contract details to settle during implementation

- Confirm authentication and authorization requirements.
- Confirm pagination parameter validation and error responses.
- Define a consistent error body for `422` responses.
- Define subscription ID type/format, ordering, duplicate behavior, and validation rules for engineers and services.
- Mount and test these routes; they are not currently present in the application.
