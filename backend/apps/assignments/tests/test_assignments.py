from collections.abc import Callable
from uuid import UUID, uuid4

from apps.assignments import public as assignments
from apps.common.result import Err, Ok


def test_a_scan_goes_to_exactly_two_different_radiologists(radiologists: list, scan_id: UUID) -> None:
    result = assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[1].id])
    assert result == Ok(2)
    assert assignments.reader_ids_for_scan(scan_id) == sorted([radiologists[0].id, radiologists[1].id])


def test_one_reader_is_refused(radiologists: list, scan_id: UUID) -> None:
    result = assignments.assign_scan(scan_id, [radiologists[0].id])
    assert isinstance(result, Err) and result.code == "need_two_readers"


def test_three_readers_are_refused(radiologists: list, scan_id: UUID) -> None:
    result = assignments.assign_scan(scan_id, [r.id for r in radiologists])
    assert isinstance(result, Err) and result.code == "need_two_readers"


def test_the_same_reader_twice_is_refused(radiologists: list, scan_id: UUID) -> None:
    result = assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[0].id])
    assert isinstance(result, Err) and result.code == "duplicate_reader"


def test_an_admin_cannot_be_a_reader(radiologists: list, admin_user, scan_id: UUID) -> None:
    result = assignments.assign_scan(scan_id, [radiologists[0].id, admin_user.id])
    assert isinstance(result, Err) and result.code == "not_a_radiologist"


def test_an_unknown_scan_is_refused(radiologists: list) -> None:
    result = assignments.assign_scan(uuid4(), [radiologists[0].id, radiologists[1].id])
    assert isinstance(result, Err) and result.code == "not_found"


def test_a_scan_cannot_be_assigned_twice(radiologists: list, scan_id: UUID) -> None:
    ids = [radiologists[0].id, radiologists[1].id]
    assignments.assign_scan(scan_id, ids)
    result = assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[2].id])
    assert isinstance(result, Err) and result.code == "already_assigned"


def test_the_server_picks_the_next_scan_in_order(radiologists: list, make_scan: Callable[[str], UUID]) -> None:
    first, second = make_scan("S1"), make_scan("S2")
    ids = [radiologists[0].id, radiologists[1].id]
    assignments.assign_scan(first, ids)
    assignments.assign_scan(second, ids)
    assert assignments.next_scan_for(radiologists[0].id) == first
    assignments.mark_done(radiologists[0].id, first)
    assert assignments.next_scan_for(radiologists[0].id) == second
    assert not assignments.can_read(radiologists[0].id, first)


def test_a_reader_cannot_read_a_scan_that_was_not_given_to_them(radiologists: list, scan_id: UUID) -> None:
    assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[1].id])
    assert not assignments.can_read(radiologists[2].id, scan_id)


def test_the_open_count_is_the_readers_own_and_drops_when_a_scan_is_done(
    radiologists: list, make_scan: Callable[[str], UUID]
) -> None:
    first, second = make_scan("S1"), make_scan("S2")
    ids = [radiologists[0].id, radiologists[1].id]
    assignments.assign_scan(first, ids)
    assignments.assign_scan(second, ids)
    assert assignments.open_count(ids[0]) == 2
    assignments.mark_done(ids[0], first)
    assert assignments.open_count(ids[0]) == 1
    assert assignments.open_count(ids[1]) == 2
    assert assignments.open_count(radiologists[2].id) == 0


def test_many_scans_are_assigned_in_the_order_given(radiologists: list, make_scan: Callable[[str], UUID]) -> None:
    first, second, third = make_scan("S1"), make_scan("S2"), make_scan("S3")
    ids = [radiologists[0].id, radiologists[1].id]
    assignments.assign_scan(third, ids)
    assert assignments.assign_scans([second, first], ids) == Ok(4)
    for expected in (third, second, first):
        assert assignments.next_scan_for(ids[1]) == expected
        assignments.mark_done(ids[1], expected)


def test_one_taken_scan_stops_the_whole_batch(radiologists: list, make_scan: Callable[[str], UUID]) -> None:
    free, taken = make_scan("S1"), make_scan("S2")
    assignments.assign_scan(taken, [radiologists[0].id, radiologists[1].id])
    result = assignments.assign_scans([free, taken], [radiologists[0].id, radiologists[2].id])
    assert isinstance(result, Err) and result.code == "already_assigned"
    assert assignments.reader_ids_for_scan(free) == []


def test_the_same_scan_listed_twice_is_refused(radiologists: list, scan_id: UUID) -> None:
    result = assignments.assign_scans([scan_id, scan_id], [radiologists[0].id, radiologists[1].id])
    assert isinstance(result, Err) and result.code == "duplicate_scan"
