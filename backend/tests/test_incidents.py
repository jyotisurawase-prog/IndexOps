"""Tests for Incident Service."""

from datetime import date

import pytest

from app.schemas.incident import IncidentCreate, IncidentUpdate
from app.services.incident_service import create_incident, update_incident


@pytest.mark.asyncio
async def test_create_incident(db_session):
    """Test creating a new incident."""
    data = IncidentCreate(
        severity="P2",
        title="Stale market data detected for AAPL",
        description="AAPL price unchanged from yesterday",
        impact="Index calculation may be inaccurate",
        suspected_cause="Market data feed issue",
    )
    incident = await create_incident(db_session, data)
    assert incident.id is not None
    assert incident.severity == "P2"
    assert incident.status == "OPEN"
    assert incident.title == "Stale market data detected for AAPL"


@pytest.mark.asyncio
async def test_update_incident(db_session):
    """Test updating an incident with audit trail."""
    # Create the incident first
    data = IncidentCreate(
        severity="P2",
        title="Test incident",
        description="Test",
    )
    incident = await create_incident(db_session, data)

    # Update it
    update_data = IncidentUpdate(
        status="INVESTIGATING",
        mitigation="Checking data feed connection",
    )
    updated = await update_incident(db_session, incident.id, update_data)
    assert updated.status == "INVESTIGATING"
    assert updated.mitigation == "Checking data feed connection"
