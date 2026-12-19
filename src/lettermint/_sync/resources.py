# Generated from src/lettermint/_async/resources.py by scripts/unasync.py — do not edit.
"""The Team API sub-clients of :class:`~lettermint.Lettermint`.

Every method uses the team token, except ``messages.reschedule``,
``messages.cancel`` and ``messages.resend``, which use the team token when it
is set and otherwise the sending token.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from typing import Any, cast

from .._generated.operations import OPERATIONS
from .._generated.types import (
    CreateInboundRuleRequest,
    CreateTeamInviteData,
    CreateTeamRoleData,
    DeleteSuppressionResponse,
    DeleteTeamRoleQuery,
    DnsVerificationSuccessResponse,
    DomainData,
    DomainListData,
    DomainMutationResponse,
    DuplicateTeamRoleData,
    GetDomainQuery,
    GetProjectQuery,
    GetReportForwardingResponse,
    GetRouteQuery,
    GetStatsQuery,
    GetTeamQuery,
    InboundDomainVerificationResponse,
    InboundRuleListResponse,
    InboundRuleMutationResponse,
    ListDomainsQuery,
    ListDomainsResponse,
    ListMessageEventsQuery,
    ListMessageEventsResponse,
    ListMessagesQuery,
    ListMessagesResponse,
    ListProjectApiTokensQuery,
    ListProjectApiTokensResponse,
    ListProjectsQuery,
    ListProjectsResponse,
    ListRoutesQuery,
    ListRoutesResponse,
    ListSuppressionsQuery,
    ListSuppressionsResponse,
    ListTeamApiTokensQuery,
    ListTeamApiTokensResponse,
    ListTeamInvitesQuery,
    ListTeamInvitesResponse,
    ListTeamMembersQuery,
    ListTeamMembersResponse,
    ListWebhookDeliveriesQuery,
    ListWebhookDeliveriesResponse,
    ListWebhooksQuery,
    ListWebhooksResponse,
    MessageData,
    MessageEventData,
    MessageListData,
    MessageResponse,
    PendingSendMailResponse,
    ProcessInboundMessageResponse,
    ProjectApiToken,
    ProjectApiTokenCreatedResponse,
    ProjectCreatedData,
    ProjectData,
    ProjectListData,
    ProjectMutationResponse,
    ProjectTrackingDomain,
    ProjectTrackingDomainMutationResponse,
    ProjectTrackingDomainVerificationResponse,
    ReportForwardingRequest,
    RescheduleMessageRequest,
    ResendMessageRequest,
    ResendReportForwardingCodeResponse,
    RetryWebhookDeliveryResponse,
    RotateProjectTokenResponse,
    RouteData,
    RouteListData,
    RouteMutationResponse,
    ScheduledMessage,
    StatsData,
    StoreDomainData,
    StoreProjectApiTokenData,
    StoreProjectData,
    StoreRouteData,
    StoreSuppressionData,
    StoreTeamApiTokenData,
    StoreWebhookData,
    SuppressedRecipientData,
    SuppressionStoreResponse,
    TeamApiToken,
    TeamApiTokenCreatedResponse,
    TeamData,
    TeamInviteData,
    TeamMemberData,
    TeamMutationResponse,
    TeamRoleData,
    TeamRoleListResponse,
    TeamUsageDetailData,
    TestWebhookData,
    TestWebhookResponse,
    UpdateDomainProjectsData,
    UpdateInboundRuleRequest,
    UpdateProjectData,
    UpdateProjectTrackingDomainData,
    UpdateReportForwardingResponse,
    UpdateRouteData,
    UpdateTeamApiTokenData,
    UpdateTeamData,
    UpdateTeamInviteData,
    UpdateTeamMemberAssignmentData,
    UpdateTeamRoleData,
    UpdateWebhookData,
    VerifyReportForwardingRequest,
    VerifyReportForwardingResponse,
    WebhookData,
    WebhookDeliveryData,
    WebhookDeliveryListData,
    WebhookListData,
    WebhookMutationResponse,
    WebhookSecretResponse,
)
from .._query import with_query_param
from .._transport import Transport
from ..exceptions import UnexpectedResponseError

__all__ = [
    "Domains",
    "InboundRules",
    "Messages",
    "ProjectApiTokens",
    "Projects",
    "ReportForwarding",
    "Routes",
    "Stats",
    "Suppressions",
    "Team",
    "TeamApiTokens",
    "TeamInvites",
    "TeamMembers",
    "TrackingDomain",
    "WebhookDeliveries",
    "Webhooks",
]


def _paginate(
    transport: Transport,
    key: str,
    label: str,
    path: Mapping[str, str] | None,
    query: Mapping[str, Any] | None,
    timeout: float | None,
) -> Iterator[Any]:
    """Follows ``next_cursor`` until it is ``None``, or repeats a cursor."""
    pagination = OPERATIONS[key].pagination
    assert pagination is not None and pagination.cursor_param is not None
    seen: set[str] = set()
    current = query
    while True:
        page = transport.request(key, label=label, path=path, query=current, timeout=timeout)
        data = page.get("data") if isinstance(page, dict) else None
        if not isinstance(data, list):
            raise UnexpectedResponseError(
                f"{label}: the API returned a page without a data array.",
                status=200,
                body=json.dumps(page),
            )
        for item in data:
            yield item
        cursor = page.get("next_cursor")
        if not isinstance(cursor, str) or not cursor or cursor in seen:
            return
        seen.add(cursor)
        current = with_query_param(query, pagination.cursor_param, cursor)


class Resource:
    """Base of the sub-clients. ``repr()`` shows no configuration and no credentials."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def _request(self, key: str, label: str, **arguments: Any) -> Any:
        return self._transport.request(key, label=label, **arguments)

    def _paginate(
        self,
        key: str,
        label: str,
        *,
        path: Mapping[str, str] | None = None,
        query: Mapping[str, Any] | None = None,
        timeout: float | None = None,
    ) -> Iterator[Any]:
        # Check the token, path parameters and options now, not at the first page.
        self._transport.prepare(key, label=label, path=path, query=query, timeout=timeout)
        return _paginate(self._transport, key, label, path, query, timeout)

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"

    def __reduce__(self) -> Any:
        raise TypeError(f"{type(self).__name__} cannot be pickled")


class Domains(Resource):
    """Sending domains. Team token."""

    def list(
        self, query: ListDomainsQuery | None = None, *, timeout: float | None = None
    ) -> ListDomainsResponse:
        """Lists domains, one page at a time."""
        return cast(
            ListDomainsResponse,
            self._request("GET /domains", "domains.list", query=query, timeout=timeout),
        )

    def iterate(
        self, query: ListDomainsQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[DomainListData]:
        """Iterates over every domain, following ``next_cursor``."""
        return self._paginate("GET /domains", "domains.iterate", query=query, timeout=timeout)

    def create(self, body: StoreDomainData, *, timeout: float | None = None) -> DomainData:
        return cast(
            DomainData,
            self._request("POST /domains", "domains.create", body=body, timeout=timeout),
        )

    def retrieve(
        self, domain_id: str, query: GetDomainQuery | None = None, *, timeout: float | None = None
    ) -> DomainData:
        return cast(
            DomainData,
            self._request(
                "GET /domains/{domainId}",
                "domains.retrieve",
                path={"domainId": domain_id},
                query=query,
                timeout=timeout,
            ),
        )

    def delete(self, domain_id: str, *, timeout: float | None = None) -> MessageResponse:
        return cast(
            MessageResponse,
            self._request(
                "DELETE /domains/{domainId}",
                "domains.delete",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )

    def verify_dns_records(
        self, domain_id: str, *, timeout: float | None = None
    ) -> DnsVerificationSuccessResponse:
        """Checks every DNS record of the domain."""
        return cast(
            DnsVerificationSuccessResponse,
            self._request(
                "POST /domains/{domainId}/dns-records/verify",
                "domains.verify_dns_records",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )

    def verify_dns_record(
        self, domain_id: str, record_id: str, *, timeout: float | None = None
    ) -> MessageResponse:
        """Checks one DNS record of the domain."""
        return cast(
            MessageResponse,
            self._request(
                "POST /domains/{domainId}/dns-records/{recordId}/verify",
                "domains.verify_dns_record",
                path={"domainId": domain_id, "recordId": record_id},
                timeout=timeout,
            ),
        )

    def update_projects(
        self, domain_id: str, body: UpdateDomainProjectsData, *, timeout: float | None = None
    ) -> DomainMutationResponse:
        """Replaces the projects that may send from the domain."""
        return cast(
            DomainMutationResponse,
            self._request(
                "PUT /domains/{domainId}/projects",
                "domains.update_projects",
                path={"domainId": domain_id},
                body=body,
                timeout=timeout,
            ),
        )

    def start_dkim_upgrade(
        self, domain_id: str, *, timeout: float | None = None
    ) -> DomainMutationResponse:
        """Starts moving a ``legacy_txt`` domain to managed DKIM.

        The response lists two new DKIM CNAME records (``verification_scope`` ``migration``) to
        add to your DNS. The current DKIM TXT record keeps signing until the upgrade completes.
        When ``dkim_transition["state"]`` is ``ready_to_activate``, call
        ``activate_dkim_upgrade``. Calling this again returns the upgrade in progress; a domain
        that already uses managed DKIM is returned unchanged.
        """
        return cast(
            DomainMutationResponse,
            self._request(
                "POST /domains/{domainId}/dkim/upgrade",
                "domains.start_dkim_upgrade",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )

    def cancel_dkim_upgrade(
        self, domain_id: str, *, timeout: float | None = None
    ) -> DomainMutationResponse:
        """Cancels the managed DKIM upgrade and removes its DKIM CNAME records.

        The domain keeps its DKIM TXT record. An upgrade cannot be cancelled after its grace
        period started (HTTP 422). Without an upgrade in progress nothing changes, and a key
        rotation is never cancelled.
        """
        return cast(
            DomainMutationResponse,
            self._request(
                "DELETE /domains/{domainId}/dkim/upgrade",
                "domains.cancel_dkim_upgrade",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )

    def activate_dkim_upgrade(
        self, domain_id: str, *, timeout: float | None = None
    ) -> DomainMutationResponse:
        """Activates the managed DKIM upgrade once both DKIM CNAME records are verified.

        Lettermint checks both records again, then starts a grace period in which both keys are
        published. The upgrade completes at ``dkim_transition["completes_after"]``, when
        ``dkim_mode`` changes to ``managed_cname``; then you can remove the old DKIM TXT record.
        HTTP 422 when there is no upgrade or it is not ready.
        """
        return cast(
            DomainMutationResponse,
            self._request(
                "POST /domains/{domainId}/dkim/upgrade/activate",
                "domains.activate_dkim_upgrade",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )

    def rotate_dkim_key(
        self, domain_id: str, *, timeout: float | None = None
    ) -> DomainMutationResponse:
        """Starts a DKIM key rotation for a domain with managed DKIM.

        The DKIM CNAME records stay the same, so no DNS change is needed. Lettermint publishes
        the new key and keeps both keys published during a grace period. Lettermint also rotates
        keys on a schedule, so this is only needed to replace a key early. Calling this again
        during a rotation returns the rotation in progress.
        """
        return cast(
            DomainMutationResponse,
            self._request(
                "POST /domains/{domainId}/dkim/rotate",
                "domains.rotate_dkim_key",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )

    def reactivate(
        self, domain_id: str, *, timeout: float | None = None
    ) -> DomainMutationResponse:
        """Reactivates an inactive domain and restarts its DNS verification.

        A domain becomes inactive (``deactivated_at`` is set) when it is not verified for 30
        days. Lettermint then removes its DKIM records, and the domain cannot send. For a domain
        with managed DKIM, reactivation creates two new DKIM CNAME records: update them in your
        DNS, because the old targets no longer exist. A domain with a DKIM TXT record keeps its
        record. The domain then starts verification again, with a new 30 days. An active domain
        is returned unchanged. HTTP 422 (``DOMAIN_REACTIVATION_UNAVAILABLE``) when the domain
        cannot be reactivated.
        """
        return cast(
            DomainMutationResponse,
            self._request(
                "POST /domains/{domainId}/reactivate",
                "domains.reactivate",
                path={"domainId": domain_id},
                timeout=timeout,
            ),
        )


class Messages(Resource):
    """Sent and received messages. Team token.

    ``reschedule``, ``cancel`` and ``resend`` also accept the sending token when
    no team token is configured.
    """

    def list(
        self, query: ListMessagesQuery | None = None, *, timeout: float | None = None
    ) -> ListMessagesResponse:
        """Lists messages, one page at a time."""
        return cast(
            ListMessagesResponse,
            self._request("GET /messages", "messages.list", query=query, timeout=timeout),
        )

    def iterate(
        self, query: ListMessagesQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[MessageListData]:
        """Iterates over every message, following ``next_cursor``."""
        return self._paginate("GET /messages", "messages.iterate", query=query, timeout=timeout)

    def retrieve(self, message_id: str, *, timeout: float | None = None) -> MessageData:
        return cast(
            MessageData,
            self._request(
                "GET /messages/{messageId}",
                "messages.retrieve",
                path={"messageId": message_id},
                timeout=timeout,
            ),
        )

    def events(
        self,
        message_id: str,
        query: ListMessageEventsQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> ListMessageEventsResponse:
        """Lists the events of a message, one page at a time."""
        return cast(
            ListMessageEventsResponse,
            self._request(
                "GET /messages/{messageId}/events",
                "messages.events",
                path={"messageId": message_id},
                query=query,
                timeout=timeout,
            ),
        )

    def iterate_events(
        self,
        message_id: str,
        query: ListMessageEventsQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> Iterator[MessageEventData]:
        """Iterates over every event of a message, following ``next_cursor``."""
        return self._paginate(
            "GET /messages/{messageId}/events",
            "messages.iterate_events",
            path={"messageId": message_id},
            query=query,
            timeout=timeout,
        )

    def source(self, message_id: str, *, timeout: float | None = None) -> str:
        """The raw RFC 822 source."""
        return cast(
            str,
            self._request(
                "GET /messages/{messageId}/source",
                "messages.source",
                path={"messageId": message_id},
                timeout=timeout,
            ),
        )

    def html(self, message_id: str, *, timeout: float | None = None) -> str:
        """The HTML body."""
        return cast(
            str,
            self._request(
                "GET /messages/{messageId}/html",
                "messages.html",
                path={"messageId": message_id},
                timeout=timeout,
            ),
        )

    def text(self, message_id: str, *, timeout: float | None = None) -> str:
        """The plain-text body."""
        return cast(
            str,
            self._request(
                "GET /messages/{messageId}/text",
                "messages.text",
                path={"messageId": message_id},
                timeout=timeout,
            ),
        )

    def reschedule(
        self, message_id: str, body: RescheduleMessageRequest, *, timeout: float | None = None
    ) -> ScheduledMessage:
        """Moves a scheduled message to another delivery time."""
        return cast(
            ScheduledMessage,
            self._request(
                "PATCH /messages/{messageId}",
                "messages.reschedule",
                path={"messageId": message_id},
                body=body,
                timeout=timeout,
            ),
        )

    def cancel(self, message_id: str, *, timeout: float | None = None) -> ScheduledMessage:
        """Cancels a scheduled message."""
        return cast(
            ScheduledMessage,
            self._request(
                "POST /messages/{messageId}/cancel",
                "messages.cancel",
                path={"messageId": message_id},
                timeout=timeout,
            ),
        )

    def process(
        self,
        message_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: float | None = None,
    ) -> ProcessInboundMessageResponse:
        """Releases one quarantined inbound message for webhook delivery."""
        return cast(
            ProcessInboundMessageResponse,
            self._request(
                "POST /messages/{messageId}/process",
                "messages.process",
                path={"messageId": message_id},
                idempotency_key=idempotency_key,
                timeout=timeout,
            ),
        )

    def resend(
        self,
        message_id: str,
        body: ResendMessageRequest | None = None,
        *,
        idempotency_key: str | None = None,
        timeout: float | None = None,
    ) -> PendingSendMailResponse:
        """Sends the stored content of a sent message again, as a new message with its own ID.

        Without ``body``, every original recipient receives it again; pass
        ``{"recipients": [...]}`` to choose some of them. The new message links to
        the original through ``resent_from_message_id``. A message can be resent
        while its content is retained (otherwise HTTP 410), at most 5 times in 24
        hours.
        """
        return cast(
            PendingSendMailResponse,
            self._request(
                "POST /messages/{messageId}/resend",
                "messages.resend",
                path={"messageId": message_id},
                **({} if body is None else {"body": body}),
                idempotency_key=idempotency_key,
                timeout=timeout,
            ),
        )


class ReportForwarding(Resource):
    """DMARC and complaint report forwarding of a project. Team token."""

    def retrieve(
        self, project_id: str, *, timeout: float | None = None
    ) -> GetReportForwardingResponse:
        return cast(
            GetReportForwardingResponse,
            self._request(
                "GET /projects/{projectId}/report-forwarding",
                "projects.report_forwarding.retrieve",
                path={"projectId": project_id},
                timeout=timeout,
            ),
        )

    def update(
        self, project_id: str, body: ReportForwardingRequest, *, timeout: float | None = None
    ) -> UpdateReportForwardingResponse:
        return cast(
            UpdateReportForwardingResponse,
            self._request(
                "PUT /projects/{projectId}/report-forwarding",
                "projects.report_forwarding.update",
                path={"projectId": project_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(self, project_id: str, *, timeout: float | None = None) -> None:
        """Disables report forwarding (HTTP 204)."""
        self._request(
            "DELETE /projects/{projectId}/report-forwarding",
            "projects.report_forwarding.delete",
            path={"projectId": project_id},
            timeout=timeout,
        )

    def verify(
        self, project_id: str, body: VerifyReportForwardingRequest, *, timeout: float | None = None
    ) -> VerifyReportForwardingResponse:
        return cast(
            VerifyReportForwardingResponse,
            self._request(
                "POST /projects/{projectId}/report-forwarding/verify",
                "projects.report_forwarding.verify",
                path={"projectId": project_id},
                body=body,
                timeout=timeout,
            ),
        )

    def resend_code(
        self, project_id: str, *, timeout: float | None = None
    ) -> ResendReportForwardingCodeResponse:
        return cast(
            ResendReportForwardingCodeResponse,
            self._request(
                "POST /projects/{projectId}/report-forwarding/resend-code",
                "projects.report_forwarding.resend_code",
                path={"projectId": project_id},
                timeout=timeout,
            ),
        )


class TrackingDomain(Resource):
    """The custom tracking domain of a project, for open and click tracking links. Team token."""

    def retrieve(
        self, project_id: str, *, timeout: float | None = None
    ) -> ProjectTrackingDomain:
        """Returns the custom tracking domain and whether its CNAME record is verified.

        ``domain`` is ``None`` when the project uses the Lettermint tracking domain.
        """
        return cast(
            ProjectTrackingDomain,
            self._request(
                "GET /projects/{projectId}/tracking-domain",
                "projects.tracking_domain.retrieve",
                path={"projectId": project_id},
                timeout=timeout,
            ),
        )

    def update(
        self,
        project_id: str,
        body: UpdateProjectTrackingDomainData,
        *,
        timeout: float | None = None,
    ) -> ProjectTrackingDomainMutationResponse:
        """Sets or replaces the custom tracking domain.

        Add a CNAME record for the domain that points to ``cname_target``. Lettermint checks it
        in the background, or call ``verify`` to check it now. Tracking links keep using the
        Lettermint tracking domain until the domain is verified. Needs a plan with custom
        tracking domains.
        """
        return cast(
            ProjectTrackingDomainMutationResponse,
            self._request(
                "PUT /projects/{projectId}/tracking-domain",
                "projects.tracking_domain.update",
                path={"projectId": project_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(self, project_id: str, *, timeout: float | None = None) -> None:
        """Removes the custom tracking domain (HTTP 204).

        Tracking links use the Lettermint tracking domain again.
        """
        self._request(
            "DELETE /projects/{projectId}/tracking-domain",
            "projects.tracking_domain.delete",
            path={"projectId": project_id},
            timeout=timeout,
        )

    def verify(
        self, project_id: str, *, timeout: float | None = None
    ) -> ProjectTrackingDomainVerificationResponse:
        """Checks the CNAME record of the custom tracking domain now.

        When the record is missing, points to another target or the DNS lookup failed, the API
        answers HTTP 422: a :class:`~lettermint.ValidationError` whose ``body`` holds the same
        verification response (``body["data"]["temporary_error"]`` is ``True`` when the lookup
        failed; try again later).
        """
        return cast(
            ProjectTrackingDomainVerificationResponse,
            self._request(
                "POST /projects/{projectId}/tracking-domain/verify",
                "projects.tracking_domain.verify",
                path={"projectId": project_id},
                timeout=timeout,
            ),
        )


class ProjectApiTokens(Resource):
    """Project API tokens (sending tokens) of a project. Team token."""

    def list(
        self,
        project_id: str,
        query: ListProjectApiTokensQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> ListProjectApiTokensResponse:
        """Lists the API tokens of a project, one page at a time.

        The list holds token metadata only; a token's value is only returned when it is created.
        """
        return cast(
            ListProjectApiTokensResponse,
            self._request(
                "GET /projects/{projectId}/api-tokens",
                "projects.api_tokens.list",
                path={"projectId": project_id},
                query=query,
                timeout=timeout,
            ),
        )

    def iterate(
        self,
        project_id: str,
        query: ListProjectApiTokensQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> Iterator[ProjectApiToken]:
        """Iterates over every API token of a project, following ``next_cursor``."""
        return self._paginate(
            "GET /projects/{projectId}/api-tokens",
            "projects.api_tokens.iterate",
            path={"projectId": project_id},
            query=query,
            timeout=timeout,
        )

    def create(
        self, project_id: str, body: StoreProjectApiTokenData, *, timeout: float | None = None
    ) -> ProjectApiTokenCreatedResponse:
        """Creates an API token for a project.

        The response holds the token value (``data["token"]``) only once: store it, it cannot be
        read again. Use it to send through the API, or as the SMTP password when SMTP is enabled
        for the project (``smtp`` then holds the SMTP settings, otherwise ``None``).
        ``"short_token": True`` creates a shorter token for devices that limit password length.
        """
        return cast(
            ProjectApiTokenCreatedResponse,
            self._request(
                "POST /projects/{projectId}/api-tokens",
                "projects.api_tokens.create",
                path={"projectId": project_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(
        self, project_id: str, token_id: str, *, timeout: float | None = None
    ) -> MessageResponse:
        """Deletes an API token of a project. The token stops working immediately."""
        return cast(
            MessageResponse,
            self._request(
                "DELETE /projects/{projectId}/api-tokens/{tokenId}",
                "projects.api_tokens.delete",
                path={"projectId": project_id, "tokenId": token_id},
                timeout=timeout,
            ),
        )


class Projects(Resource):
    """Projects. Team token."""

    def __init__(self, transport: Transport) -> None:
        super().__init__(transport)
        #: Report forwarding of a project.
        self.report_forwarding = ReportForwarding(transport)
        #: API tokens of a project.
        self.api_tokens = ProjectApiTokens(transport)
        #: The custom tracking domain of a project.
        self.tracking_domain = TrackingDomain(transport)

    def list(
        self, query: ListProjectsQuery | None = None, *, timeout: float | None = None
    ) -> ListProjectsResponse:
        """Lists projects, one page at a time."""
        return cast(
            ListProjectsResponse,
            self._request("GET /projects", "projects.list", query=query, timeout=timeout),
        )

    def iterate(
        self, query: ListProjectsQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[ProjectListData]:
        """Iterates over every project, following ``next_cursor``."""
        return self._paginate("GET /projects", "projects.iterate", query=query, timeout=timeout)

    def create(
        self, body: StoreProjectData, *, timeout: float | None = None
    ) -> ProjectCreatedData:
        """Creates a project. The response holds its sending token once (``api_token``)."""
        return cast(
            ProjectCreatedData,
            self._request("POST /projects", "projects.create", body=body, timeout=timeout),
        )

    def retrieve(
        self, project_id: str, query: GetProjectQuery | None = None, *, timeout: float | None = None
    ) -> ProjectData:
        return cast(
            ProjectData,
            self._request(
                "GET /projects/{projectId}",
                "projects.retrieve",
                path={"projectId": project_id},
                query=query,
                timeout=timeout,
            ),
        )

    def update(
        self, project_id: str, body: UpdateProjectData, *, timeout: float | None = None
    ) -> ProjectMutationResponse:
        return cast(
            ProjectMutationResponse,
            self._request(
                "PUT /projects/{projectId}",
                "projects.update",
                path={"projectId": project_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(self, project_id: str, *, timeout: float | None = None) -> MessageResponse:
        return cast(
            MessageResponse,
            self._request(
                "DELETE /projects/{projectId}",
                "projects.delete",
                path={"projectId": project_id},
                timeout=timeout,
            ),
        )

    def rotate_token(
        self, project_id: str, *, timeout: float | None = None
    ) -> RotateProjectTokenResponse:
        """Rotates the project's legacy sending token. Deprecated by the API.

        Use ``api_tokens`` to list, create or delete specific tokens.
        """
        return cast(
            RotateProjectTokenResponse,
            self._request(
                "POST /projects/{projectId}/rotate-token",
                "projects.rotate_token",
                path={"projectId": project_id},
                timeout=timeout,
            ),
        )


class InboundRules(Resource):
    """Inbound rules of an inbound route. Team token.

    A rule applies one action to messages whose From address matches one of its senders: an
    email address, or a domain together with its subdomains. Rules are checked in order, and the
    first matching rule decides. ``allow`` skips the spam threshold, but only for senders that
    pass DMARC, or aligned DKIM or SPF; otherwise the next rule is checked. ``quarantine`` holds
    the message in quarantine. ``reject`` refuses it during the SMTP transaction with a 550
    reply; it is not stored or billed. Messages that no rule matches follow the route's
    ``inbound_unmatched_action``.
    """

    def list(self, route_id: str, *, timeout: float | None = None) -> InboundRuleListResponse:
        """Lists the inbound rules of a route, in the order they are checked (at most 50)."""
        return cast(
            InboundRuleListResponse,
            self._request(
                "GET /routes/{routeId}/inbound-rules",
                "routes.inbound_rules.list",
                path={"routeId": route_id},
                timeout=timeout,
            ),
        )

    def create(
        self, route_id: str, body: CreateInboundRuleRequest, *, timeout: float | None = None
    ) -> InboundRuleMutationResponse:
        """Adds an inbound rule to a route (HTTP 201).

        ``senders`` takes 1 to 1,000 email addresses or domains. Without ``position``, the rule
        goes below the other rules. A sender that another rule with the same action already has
        is a validation error (HTTP 422, a :class:`~lettermint.ValidationError`).
        """
        return cast(
            InboundRuleMutationResponse,
            self._request(
                "POST /routes/{routeId}/inbound-rules",
                "routes.inbound_rules.create",
                path={"routeId": route_id},
                body=body,
                timeout=timeout,
            ),
        )

    def update(
        self,
        route_id: str,
        rule_id: str,
        body: UpdateInboundRuleRequest,
        *,
        timeout: float | None = None,
    ) -> InboundRuleMutationResponse:
        """Changes the action, senders or position of an inbound rule (``PATCH``).

        Leave a field out to keep it. ``senders`` replaces the current senders. A new
        ``position`` moves the other rules to make room.
        """
        return cast(
            InboundRuleMutationResponse,
            self._request(
                "PATCH /routes/{routeId}/inbound-rules/{ruleId}",
                "routes.inbound_rules.update",
                path={"routeId": route_id, "ruleId": rule_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(
        self, route_id: str, rule_id: str, *, timeout: float | None = None
    ) -> MessageResponse:
        """Deletes an inbound rule."""
        return cast(
            MessageResponse,
            self._request(
                "DELETE /routes/{routeId}/inbound-rules/{ruleId}",
                "routes.inbound_rules.delete",
                path={"routeId": route_id, "ruleId": rule_id},
                timeout=timeout,
            ),
        )


class Routes(Resource):
    """Routes of a project. Team token."""

    def __init__(self, transport: Transport) -> None:
        super().__init__(transport)
        #: Inbound rules of an inbound route.
        self.inbound_rules = InboundRules(transport)

    def list(
        self, project_id: str, query: ListRoutesQuery | None = None, *, timeout: float | None = None
    ) -> ListRoutesResponse:
        """Lists the routes of a project, one page at a time."""
        return cast(
            ListRoutesResponse,
            self._request(
                "GET /projects/{projectId}/routes",
                "routes.list",
                path={"projectId": project_id},
                query=query,
                timeout=timeout,
            ),
        )

    def iterate(
        self, project_id: str, query: ListRoutesQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[RouteListData]:
        """Iterates over every route of a project, following ``next_cursor``."""
        return self._paginate(
            "GET /projects/{projectId}/routes",
            "routes.iterate",
            path={"projectId": project_id},
            query=query,
            timeout=timeout,
        )

    def create(
        self, project_id: str, body: StoreRouteData, *, timeout: float | None = None
    ) -> RouteMutationResponse:
        return cast(
            RouteMutationResponse,
            self._request(
                "POST /projects/{projectId}/routes",
                "routes.create",
                path={"projectId": project_id},
                body=body,
                timeout=timeout,
            ),
        )

    def retrieve(
        self, route_id: str, query: GetRouteQuery | None = None, *, timeout: float | None = None
    ) -> RouteData:
        return cast(
            RouteData,
            self._request(
                "GET /routes/{routeId}",
                "routes.retrieve",
                path={"routeId": route_id},
                query=query,
                timeout=timeout,
            ),
        )

    def update(
        self, route_id: str, body: UpdateRouteData, *, timeout: float | None = None
    ) -> RouteMutationResponse:
        return cast(
            RouteMutationResponse,
            self._request(
                "PUT /routes/{routeId}",
                "routes.update",
                path={"routeId": route_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(self, route_id: str, *, timeout: float | None = None) -> MessageResponse:
        return cast(
            MessageResponse,
            self._request(
                "DELETE /routes/{routeId}",
                "routes.delete",
                path={"routeId": route_id},
                timeout=timeout,
            ),
        )

    def verify_inbound_domain(
        self, route_id: str, *, timeout: float | None = None
    ) -> InboundDomainVerificationResponse:
        return cast(
            InboundDomainVerificationResponse,
            self._request(
                "POST /routes/{routeId}/verify-inbound-domain",
                "routes.verify_inbound_domain",
                path={"routeId": route_id},
                timeout=timeout,
            ),
        )


class Stats(Resource):
    """Sending statistics. Team token."""

    def retrieve(self, query: GetStatsQuery, *, timeout: float | None = None) -> StatsData:
        """Daily statistics between ``from`` and ``to`` (``YYYY-MM-DD``, at most 90 days)."""
        return cast(
            StatsData,
            self._request("GET /stats", "stats.retrieve", query=query, timeout=timeout),
        )


class Suppressions(Resource):
    """The suppression list. Team token."""

    def list(
        self, query: ListSuppressionsQuery | None = None, *, timeout: float | None = None
    ) -> ListSuppressionsResponse:
        """Lists suppressions, one page at a time."""
        return cast(
            ListSuppressionsResponse,
            self._request(
                "GET /suppressions", "suppressions.list", query=query, timeout=timeout
            ),
        )

    def iterate(
        self, query: ListSuppressionsQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[SuppressedRecipientData]:
        """Iterates over every suppression, following ``next_cursor``."""
        return self._paginate(
            "GET /suppressions", "suppressions.iterate", query=query, timeout=timeout
        )

    def create(
        self, body: StoreSuppressionData, *, timeout: float | None = None
    ) -> SuppressionStoreResponse:
        return cast(
            SuppressionStoreResponse,
            self._request(
                "POST /suppressions", "suppressions.create", body=body, timeout=timeout
            ),
        )

    def delete(
        self, suppression_id: str, *, timeout: float | None = None
    ) -> DeleteSuppressionResponse:
        return cast(
            DeleteSuppressionResponse,
            self._request(
                "DELETE /suppressions/{suppressionId}",
                "suppressions.delete",
                path={"suppressionId": suppression_id},
                timeout=timeout,
            ),
        )


class TeamMembers(Resource):
    """Team members. Team token."""

    def list(
        self, query: ListTeamMembersQuery | None = None, *, timeout: float | None = None
    ) -> ListTeamMembersResponse:
        """Lists team members, one page at a time.

        ``{"filter": {"project_id": ...}}`` returns only the members who can access that project.
        """
        return cast(
            ListTeamMembersResponse,
            self._request(
                "GET /team/members", "team.members.list", query=query, timeout=timeout
            ),
        )

    def iterate(
        self, query: ListTeamMembersQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[TeamMemberData]:
        """Iterates over every team member, following ``next_cursor``."""
        return self._paginate(
            "GET /team/members", "team.members.iterate", query=query, timeout=timeout
        )

    def retrieve(self, user_id: str, *, timeout: float | None = None) -> TeamMemberData:
        return cast(
            TeamMemberData,
            self._request(
                "GET /team/members/{userId}",
                "team.members.retrieve",
                path={"userId": user_id},
                timeout=timeout,
            ),
        )

    def update_assignment(
        self, user_id: str, body: UpdateTeamMemberAssignmentData, *, timeout: float | None = None
    ) -> TeamMemberData:
        """Changes a member's role and project access."""
        return cast(
            TeamMemberData,
            self._request(
                "PUT /team/members/{userId}/assignment",
                "team.members.update_assignment",
                path={"userId": user_id},
                body=body,
                timeout=timeout,
            ),
        )

    def remove(self, user_id: str, *, timeout: float | None = None) -> MessageResponse:
        """Removes a member from the team. The Owner cannot be removed."""
        return cast(
            MessageResponse,
            self._request(
                "DELETE /team/members/{userId}",
                "team.members.remove",
                path={"userId": user_id},
                timeout=timeout,
            ),
        )


class TeamInvites(Resource):
    """Pending invitations to the team. Team token."""

    def list(
        self, query: ListTeamInvitesQuery | None = None, *, timeout: float | None = None
    ) -> ListTeamInvitesResponse:
        """Lists pending invites, one page at a time."""
        return cast(
            ListTeamInvitesResponse,
            self._request(
                "GET /team/invites", "team.invites.list", query=query, timeout=timeout
            ),
        )

    def iterate(
        self, query: ListTeamInvitesQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[TeamInviteData]:
        """Iterates over every pending invite, following ``next_cursor``."""
        return self._paginate(
            "GET /team/invites", "team.invites.iterate", query=query, timeout=timeout
        )

    def retrieve(self, invite_id: str, *, timeout: float | None = None) -> TeamInviteData:
        return cast(
            TeamInviteData,
            self._request(
                "GET /team/invites/{inviteId}",
                "team.invites.retrieve",
                path={"inviteId": invite_id},
                timeout=timeout,
            ),
        )

    def create(
        self, body: CreateTeamInviteData, *, timeout: float | None = None
    ) -> TeamInviteData:
        """Invites a person to the team and emails the invitation.

        The team needs a free seat, and the Owner role cannot be assigned.
        """
        return cast(
            TeamInviteData,
            self._request(
                "POST /team/invites", "team.invites.create", body=body, timeout=timeout
            ),
        )

    def update(
        self, invite_id: str, body: UpdateTeamInviteData, *, timeout: float | None = None
    ) -> TeamInviteData:
        """Replaces the email address, role and project access of a pending invite.

        A new invitation email is sent only when the address changes.
        """
        return cast(
            TeamInviteData,
            self._request(
                "PUT /team/invites/{inviteId}",
                "team.invites.update",
                path={"inviteId": invite_id},
                body=body,
                timeout=timeout,
            ),
        )

    def revoke(self, invite_id: str, *, timeout: float | None = None) -> MessageResponse:
        """Revokes a pending invite."""
        return cast(
            MessageResponse,
            self._request(
                "DELETE /team/invites/{inviteId}",
                "team.invites.revoke",
                path={"inviteId": invite_id},
                timeout=timeout,
            ),
        )


class TeamApiTokens(Resource):
    """Team API tokens. Team token."""

    def list(
        self, query: ListTeamApiTokensQuery | None = None, *, timeout: float | None = None
    ) -> ListTeamApiTokensResponse:
        """Lists the team's API tokens, one page at a time.

        The list holds token metadata only; a token's value is only returned when it is created.
        """
        return cast(
            ListTeamApiTokensResponse,
            self._request(
                "GET /team/api-tokens", "team.api_tokens.list", query=query, timeout=timeout
            ),
        )

    def iterate(
        self, query: ListTeamApiTokensQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[TeamApiToken]:
        """Iterates over every team API token, following ``next_cursor``."""
        return self._paginate(
            "GET /team/api-tokens", "team.api_tokens.iterate", query=query, timeout=timeout
        )

    def create(
        self, body: StoreTeamApiTokenData, *, timeout: float | None = None
    ) -> TeamApiTokenCreatedResponse:
        """Creates a team API token.

        The new token can only have abilities that the requesting token has. It copies the
        requesting token's IP allowlist, and it can't outlive the requesting token
        (``expires_at`` defaults to its expiry). The response holds the token value
        (``data["token"]``) only once: store it, it cannot be read again.
        """
        return cast(
            TeamApiTokenCreatedResponse,
            self._request(
                "POST /team/api-tokens", "team.api_tokens.create", body=body, timeout=timeout
            ),
        )

    def update(
        self, token_id: str, body: UpdateTeamApiTokenData, *, timeout: float | None = None
    ) -> TeamApiToken:
        """Renames a team API token or replaces its abilities.

        ``abilities`` replaces the token's complete list. A token can only change tokens whose
        abilities it also has, and only to abilities it has (HTTP 403 otherwise). To add
        abilities, the changed token must be limited to the requesting token's IP allowlist and
        must not expire after it. Leave a field out to keep it. Returns the updated token
        metadata; the token value is not returned again.
        """
        return cast(
            TeamApiToken,
            self._request(
                "PUT /team/api-tokens/{tokenId}",
                "team.api_tokens.update",
                path={"tokenId": token_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(self, token_id: str, *, timeout: float | None = None) -> MessageResponse:
        """Deletes a team API token. The token stops working immediately.

        A token can only delete tokens whose abilities it also has.
        """
        return cast(
            MessageResponse,
            self._request(
                "DELETE /team/api-tokens/{tokenId}",
                "team.api_tokens.delete",
                path={"tokenId": token_id},
                timeout=timeout,
            ),
        )


class Team(Resource):
    """The team of the token. Team token."""

    def __init__(self, transport: Transport) -> None:
        super().__init__(transport)
        #: Team members.
        self.members = TeamMembers(transport)
        #: Pending invitations to the team.
        self.invites = TeamInvites(transport)
        #: Team API tokens.
        self.api_tokens = TeamApiTokens(transport)

    def retrieve(
        self, query: GetTeamQuery | None = None, *, timeout: float | None = None
    ) -> TeamData:
        return cast(
            TeamData,
            self._request("GET /team", "team.retrieve", query=query, timeout=timeout),
        )

    def update(
        self, body: UpdateTeamData, *, timeout: float | None = None
    ) -> TeamMutationResponse:
        return cast(
            TeamMutationResponse,
            self._request("PUT /team", "team.update", body=body, timeout=timeout),
        )

    def usage(self, *, timeout: float | None = None) -> TeamUsageDetailData:
        """Usage of the current and previous billing periods."""
        return cast(
            TeamUsageDetailData,
            self._request("GET /team/usage", "team.usage", timeout=timeout),
        )

    def roles(self, *, timeout: float | None = None) -> TeamRoleListResponse:
        """The roles that can be assigned to members."""
        return cast(
            TeamRoleListResponse,
            self._request("GET /team/roles", "team.roles", timeout=timeout),
        )

    def retrieve_role(self, role_id: str, *, timeout: float | None = None) -> TeamRoleData:
        return cast(
            TeamRoleData,
            self._request(
                "GET /team/roles/{roleId}",
                "team.retrieve_role",
                path={"roleId": role_id},
                timeout=timeout,
            ),
        )

    def create_role(
        self, body: CreateTeamRoleData, *, timeout: float | None = None
    ) -> TeamRoleData:
        """Creates a custom role.

        Needs a plan with custom roles. The permissions must include the permissions they depend
        on, and role names are unique within the team.
        """
        return cast(
            TeamRoleData,
            self._request("POST /team/roles", "team.create_role", body=body, timeout=timeout),
        )

    def update_role(
        self, role_id: str, body: UpdateTeamRoleData, *, timeout: float | None = None
    ) -> TeamRoleData:
        """Replaces the name, description and permissions of a custom role.

        Built-in roles cannot be changed.
        """
        return cast(
            TeamRoleData,
            self._request(
                "PUT /team/roles/{roleId}",
                "team.update_role",
                path={"roleId": role_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete_role(
        self,
        role_id: str,
        query: DeleteTeamRoleQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> MessageResponse:
        """Deletes a custom role. Built-in roles cannot be deleted.

        While the role is still assigned to members, invites or SCIM groups, pass
        ``{"replacement_role_id": ...}``: the role that receives those assignments.
        """
        return cast(
            MessageResponse,
            self._request(
                "DELETE /team/roles/{roleId}",
                "team.delete_role",
                path={"roleId": role_id},
                query=query,
                timeout=timeout,
            ),
        )

    def duplicate_role(
        self, role_id: str, body: DuplicateTeamRoleData, *, timeout: float | None = None
    ) -> TeamRoleData:
        """Copies a role under a new name. The Owner role cannot be duplicated.

        Without a ``description``, the copy keeps the description of the source role.
        """
        return cast(
            TeamRoleData,
            self._request(
                "POST /team/roles/{roleId}/duplicate",
                "team.duplicate_role",
                path={"roleId": role_id},
                body=body,
                timeout=timeout,
            ),
        )


class WebhookDeliveries(Resource):
    """Delivery attempts of a webhook. Team token."""

    def list(
        self,
        webhook_id: str,
        query: ListWebhookDeliveriesQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> ListWebhookDeliveriesResponse:
        """Lists the deliveries of a webhook, one page at a time."""
        return cast(
            ListWebhookDeliveriesResponse,
            self._request(
                "GET /webhooks/{webhookId}/deliveries",
                "webhooks.deliveries.list",
                path={"webhookId": webhook_id},
                query=query,
                timeout=timeout,
            ),
        )

    def iterate(
        self,
        webhook_id: str,
        query: ListWebhookDeliveriesQuery | None = None,
        *,
        timeout: float | None = None,
    ) -> Iterator[WebhookDeliveryListData]:
        """Iterates over every delivery of a webhook, following ``next_cursor``."""
        return self._paginate(
            "GET /webhooks/{webhookId}/deliveries",
            "webhooks.deliveries.iterate",
            path={"webhookId": webhook_id},
            query=query,
            timeout=timeout,
        )

    def retrieve(
        self, webhook_id: str, delivery_id: str, *, timeout: float | None = None
    ) -> WebhookDeliveryData:
        return cast(
            WebhookDeliveryData,
            self._request(
                "GET /webhooks/{webhookId}/deliveries/{deliveryId}",
                "webhooks.deliveries.retrieve",
                path={"webhookId": webhook_id, "deliveryId": delivery_id},
                timeout=timeout,
            ),
        )

    def retry(
        self, webhook_id: str, delivery_id: str, *, timeout: float | None = None
    ) -> RetryWebhookDeliveryResponse:
        """Sends the delivery's original payload to the webhook again now.

        The retry counts as a delivery attempt; when it fails with a retryable error, the
        automatic retries continue. The API answers ``409`` (a :class:`~lettermint.ConflictError`)
        when the webhook is disabled, the delivery cannot be retried or a retry is in progress.
        """
        return cast(
            RetryWebhookDeliveryResponse,
            self._request(
                "POST /webhooks/{webhookId}/deliveries/{deliveryId}/retry",
                "webhooks.deliveries.retry",
                path={"webhookId": webhook_id, "deliveryId": delivery_id},
                timeout=timeout,
            ),
        )


class Webhooks(Resource):
    """Webhook endpoints. Team token. To verify incoming deliveries, use :class:`~lettermint.Webhook`."""

    def __init__(self, transport: Transport) -> None:
        super().__init__(transport)
        #: Delivery attempts of a webhook.
        self.deliveries = WebhookDeliveries(transport)

    def list(
        self, query: ListWebhooksQuery | None = None, *, timeout: float | None = None
    ) -> ListWebhooksResponse:
        """Lists webhooks, one page at a time."""
        return cast(
            ListWebhooksResponse,
            self._request("GET /webhooks", "webhooks.list", query=query, timeout=timeout),
        )

    def iterate(
        self, query: ListWebhooksQuery | None = None, *, timeout: float | None = None
    ) -> Iterator[WebhookListData]:
        """Iterates over every webhook, following ``next_cursor``."""
        return self._paginate("GET /webhooks", "webhooks.iterate", query=query, timeout=timeout)

    def create(
        self, body: StoreWebhookData, *, timeout: float | None = None
    ) -> WebhookSecretResponse:
        """Creates a webhook. The response holds its signing secret once."""
        return cast(
            WebhookSecretResponse,
            self._request("POST /webhooks", "webhooks.create", body=body, timeout=timeout),
        )

    def retrieve(self, webhook_id: str, *, timeout: float | None = None) -> WebhookData:
        return cast(
            WebhookData,
            self._request(
                "GET /webhooks/{webhookId}",
                "webhooks.retrieve",
                path={"webhookId": webhook_id},
                timeout=timeout,
            ),
        )

    def update(
        self, webhook_id: str, body: UpdateWebhookData, *, timeout: float | None = None
    ) -> WebhookMutationResponse:
        return cast(
            WebhookMutationResponse,
            self._request(
                "PUT /webhooks/{webhookId}",
                "webhooks.update",
                path={"webhookId": webhook_id},
                body=body,
                timeout=timeout,
            ),
        )

    def delete(self, webhook_id: str, *, timeout: float | None = None) -> MessageResponse:
        return cast(
            MessageResponse,
            self._request(
                "DELETE /webhooks/{webhookId}",
                "webhooks.delete",
                path={"webhookId": webhook_id},
                timeout=timeout,
            ),
        )

    def test(
        self,
        webhook_id: str,
        body: TestWebhookData | None = None,
        *,
        timeout: float | None = None,
    ) -> TestWebhookResponse:
        """Sends a test delivery to the webhook.

        Without ``body``, it sends a ``webhook.test`` event. Pass ``{"event": ...}`` with one of
        the webhook's events to send a sample of that event, and ``"email"`` to choose the address
        in it (the recipient of an outbound message event, the sender of an inbound event, or the
        suppressed address of a suppression event). A sample has the shape of the real event,
        ``"test": true`` and IDs that do not exist.
        """
        return cast(
            TestWebhookResponse,
            self._request(
                "POST /webhooks/{webhookId}/test",
                "webhooks.test",
                path={"webhookId": webhook_id},
                **({} if body is None else {"body": body}),
                timeout=timeout,
            ),
        )

    def regenerate_secret(
        self, webhook_id: str, *, timeout: float | None = None
    ) -> WebhookSecretResponse:
        """Replaces the signing secret. The response holds the new secret once."""
        return cast(
            WebhookSecretResponse,
            self._request(
                "POST /webhooks/{webhookId}/regenerate-secret",
                "webhooks.regenerate_secret",
                path={"webhookId": webhook_id},
                timeout=timeout,
            ),
        )
