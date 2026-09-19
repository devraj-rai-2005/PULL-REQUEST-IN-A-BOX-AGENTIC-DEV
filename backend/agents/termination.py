from typing import Sequence

from autogen_agentchat.base import TerminationCondition
from autogen_agentchat.messages import ChatMessage, StopMessage


class ReviewerApprovalTermination(TerminationCondition):
    """
    Terminates the multi-agent conversation only when the Code Reviewer
    explicitly outputs the configured approval keyword.
    """

    def __init__(self, approval_keyword: str = "APPROVE_AND_TERMINATE"):
        self._keyword = approval_keyword
        self._is_terminated = False

    @property
    def terminated(self) -> bool:
        """Required by AutoGen's TerminationCondition interface."""
        return self._is_terminated

    @property
    def is_terminated(self) -> bool:
        """
        Backward-compatible convenience property used by our tests
        and application code.
        """
        return self._is_terminated

    async def __call__(
        self,
        messages: Sequence[ChatMessage],
    ) -> StopMessage | None:
        if not messages:
            return None

        last_message = messages[-1]
        content = getattr(last_message, "content", "")

        if isinstance(content, str) and self._keyword in content:
            self._is_terminated = True

            return StopMessage(
                content=(
                    f"Workflow terminated: Code Reviewer emitted "
                    f"'{self._keyword}'."
                ),
                source="ReviewerApprovalTermination",
            )

        return None

    async def reset(self) -> None:
        self._is_terminated = False

