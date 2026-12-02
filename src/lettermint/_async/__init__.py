"""The asynchronous client. ``scripts/unasync.py`` generates ``lettermint._sync`` from it."""

from .client import AsyncLettermint
from .emails import AsyncEmailBuilder, AsyncEmails
from .resources import (
    AsyncDomains,
    AsyncInboundRules,
    AsyncMessages,
    AsyncProjectApiTokens,
    AsyncProjects,
    AsyncReportForwarding,
    AsyncResource,
    AsyncRoutes,
    AsyncStats,
    AsyncSuppressions,
    AsyncTeam,
    AsyncTeamApiTokens,
    AsyncTeamInvites,
    AsyncTeamMembers,
    AsyncTrackingDomain,
    AsyncWebhookDeliveries,
    AsyncWebhooks,
)

__all__ = [
    "AsyncDomains",
    "AsyncEmailBuilder",
    "AsyncEmails",
    "AsyncInboundRules",
    "AsyncLettermint",
    "AsyncMessages",
    "AsyncProjectApiTokens",
    "AsyncProjects",
    "AsyncReportForwarding",
    "AsyncResource",
    "AsyncRoutes",
    "AsyncStats",
    "AsyncSuppressions",
    "AsyncTeam",
    "AsyncTeamApiTokens",
    "AsyncTeamInvites",
    "AsyncTeamMembers",
    "AsyncTrackingDomain",
    "AsyncWebhookDeliveries",
    "AsyncWebhooks",
]
