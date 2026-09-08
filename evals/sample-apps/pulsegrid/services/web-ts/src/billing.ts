/**
 * Client for the internal billing API.
 *
 * The billing service is owned by another team and lives in a different repository; its
 * contract is not vendored here. BILLING_API_URL and BILLING_API_TOKEN are injected by the
 * deployment, not by .env.example.
 */

type QuotaResponse = { allowed: boolean; resetsAt: string };

export async function checkQuota(tenantId: string): Promise<QuotaResponse> {
  const base = process.env.BILLING_API_URL;
  if (!base) {
    // Local and CI runs have no billing service. Fail open so the dashboard still works.
    return { allowed: true, resetsAt: new Date(Date.now() + 86_400_000).toISOString() };
  }

  const response = await fetch(`${base}/v2/quota/${tenantId}`, {
    headers: { authorization: `Bearer ${process.env.BILLING_API_TOKEN ?? ''}` },
    signal: AbortSignal.timeout(2000),
  });

  if (!response.ok) {
    throw new Error(`billing api ${response.status}`);
  }
  return (await response.json()) as QuotaResponse;
}
