"""Pytest configuration and shared fixtures."""

import asyncio
from datetime import date
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models import Base
from app.models.constituent import Constituent
from app.models.price import Price

# Use SQLite for testing (async via aiosqlite)
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    """Create an in-memory SQLite database for testing."""
    engine = create_async_engine(TEST_DB_URL, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def sample_constituents(db_session: AsyncSession):
    """Create sample constituents for testing."""
    tickers = [
        ("AAPL", "Apple Inc."),
        ("MSFT", "Microsoft Corp"),
        ("GOOGL", "Alphabet Inc."),
        ("AMZN", "Amazon.com Inc."),
        ("TSLA", "Tesla Inc."),
    ]
    weight = 1.0 / len(tickers)
    constituents = []
    for ticker, name in tickers:
        c = Constituent(
            ticker=ticker,
            name=name,
            weight=weight,
            shares=1000000,
            currency="USD",
            active=True,
            added_date=date(2026, 1, 1),
        )
        db_session.add(c)
        constituents.append(c)

    await db_session.flush()
    return constituents


@pytest_asyncio.fixture
async def sample_prices(db_session: AsyncSession, sample_constituents):
    """Create sample prices for testing."""
    prices = []
    # Day 1
    for c in sample_constituents:
        base_price = {"AAPL": 200, "MSFT": 400,
                      "GOOGL": 175, "AMZN": 190, "TSLA": 250}
        p = Price(
            ticker=c.ticker,
            date=date(2026, 4, 1),
            close=base_price.get(c.ticker, 100),
            open=base_price.get(c.ticker, 100) - 2,
            high=base_price.get(c.ticker, 100) + 3,
            low=base_price.get(c.ticker, 100) - 3,
            volume=1000000,
            source="test",
        )
        db_session.add(p)
        prices.append(p)

    # Day 2 (with some movement)
    movements = {"AAPL": 205, "MSFT": 408,
                 "GOOGL": 172, "AMZN": 195, "TSLA": 245}
    for c in sample_constituents:
        p = Price(
            ticker=c.ticker,
            date=date(2026, 4, 2),
            close=movements.get(c.ticker, 100),
            open=movements.get(c.ticker, 100) - 1,
            high=movements.get(c.ticker, 100) + 2,
            low=movements.get(c.ticker, 100) - 2,
            volume=1200000,
            source="test",
        )
        db_session.add(p)
        prices.append(p)

    await db_session.flush()
    return prices
