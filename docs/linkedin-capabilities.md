# LinkedIn API Capability Review

## Confirmed self-service capabilities

LinkedIn's open permissions include:

- OpenID Connect profile information
- OpenID Connect email information
- `w_member_social` for posting, commenting, and liking on behalf of an authenticated member

These capabilities use OAuth 2.0 member authorization. The user must explicitly authorize the application before it can act on their behalf.

## Restricted capabilities

LinkedIn messaging and communication APIs exist, but access is restricted by product, partner status, and application approval. We must not assume that a normal developer application can read or send personal messages.

Organization, marketing, sales, and communication features may require additional products, permissions, or LinkedIn review.

## MVP decision

The first LinkedIn integration will support:

1. OAuth sign-in where configured.
2. Reading approved basic member information.
3. Preparing LinkedIn post content.
4. Publishing a post only after explicit user confirmation and valid `w_member_social` access.

Direct-message automation will remain disabled unless LinkedIn grants the required communication access. Browser scraping and browser-based automation are prohibited.

## Official references

- [LinkedIn API overview](https://learn.microsoft.com/en-us/linkedin)
- [Getting access to LinkedIn APIs](https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access)
- [Share on LinkedIn](https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin)
- [Communication APIs](https://learn.microsoft.com/en-us/linkedin/shared/integrations/communications/overview)
