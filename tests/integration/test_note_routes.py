from collections.abc import Awaitable, Callable

from httpx import AsyncClient

from app.core.constants import MAX_NOTES_PER_OWNER


async def _post(client: AsyncClient, text: str) -> int:
    return (await client.post("/api/v1/notes", json={"text": text})).status_code


async def test_notes_require_auth(client: AsyncClient) -> None:
    assert (await client.get("/api/v1/notes")).status_code == 401
    assert (await client.post("/api/v1/notes", json={"text": "x"})).status_code == 401


async def test_create_answers_201_with_the_stored_note(
    auth_client: AsyncClient,
) -> None:
    response = await auth_client.post("/api/v1/notes", json={"text": "remember"})

    assert response.status_code == 201
    note = response.json()
    assert note["text"] == "remember"
    assert set(note) == {"id", "owner_id", "text", "created_at"}


async def test_list_is_a_plain_list_newest_first(auth_client: AsyncClient) -> None:
    await _post(auth_client, "first")
    await _post(auth_client, "second")

    listed = await auth_client.get("/api/v1/notes")

    assert listed.status_code == 200
    assert [note["text"] for note in listed.json()] == ["second", "first"]


async def test_notes_stay_with_their_owner(
    auth_client: AsyncClient,
    user_factory: Callable[..., Awaitable[dict[str, object]]],
) -> None:
    await _post(auth_client, "mine")
    await user_factory(email="other@example.com", password="secret123")
    login = await auth_client.post(
        "/api/v1/auth/login",
        data={"username": "other@example.com", "password": "secret123"},
    )
    auth_client.headers["Authorization"] = f"Bearer {login.json()['access_token']}"

    assert (await auth_client.get("/api/v1/notes")).json() == []


async def test_a_note_past_the_limit_is_a_conflict_with_a_code(
    auth_client: AsyncClient,
) -> None:
    for index in range(MAX_NOTES_PER_OWNER):
        assert await _post(auth_client, f"note {index}") == 201

    refused = await auth_client.post("/api/v1/notes", json={"text": "one too many"})

    assert refused.status_code == 409
    assert refused.json()["code"] == "note.limitReached"
    assert refused.json()["params"] == {"limit": MAX_NOTES_PER_OWNER}
    assert len((await auth_client.get("/api/v1/notes")).json()) == MAX_NOTES_PER_OWNER


async def test_the_text_must_be_between_one_and_280_characters(
    auth_client: AsyncClient,
) -> None:
    assert await _post(auth_client, "") == 422
    assert await _post(auth_client, "x" * 281) == 422
    assert await _post(auth_client, "x" * 280) == 201
