import pytest
from autogen_agentchat.messages import TextMessage
from backend.agents.termination import ReviewerApprovalTermination


@pytest.mark.asyncio
async def test_reviewer_approval_termination_trigger():
    termination = ReviewerApprovalTermination(approval_keyword="APPROVE_AND_TERMINATE")

    # Message without keyword
    msg1 = TextMessage(content="Code looks ok, but run tests first.", source="CodeReviewer")
    stop1 = await termination([msg1])
    assert stop1 is None
    assert termination.is_terminated is False

    # Message with exact approval keyword
    msg2 = TextMessage(
        content="All tests passed. Security audit green. APPROVE_AND_TERMINATE",
        source="CodeReviewer",
    )
    stop2 = await termination([msg2])
    assert stop2 is not None
    assert termination.is_terminated is True
    assert "APPROVE_AND_TERMINATE" in stop2.content