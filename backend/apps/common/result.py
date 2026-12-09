"""Typed results. Services return these instead of raising for expected failures."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ok[T]:
    value: T


@dataclass(frozen=True)
class Err:
    code: str
    message: str


type Result[T] = Ok[T] | Err
