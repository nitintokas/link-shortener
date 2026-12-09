import { ClickHistory } from "../../click-history";
import { listClicks, type ClickRecord } from "../../links";

export const dynamic = "force-dynamic";

export default async function ClickHistoryPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  let clicks: ClickRecord[] = [];
  let loadError: string | null = null;
  try {
    clicks = await listClicks(slug);
  } catch (error) {
    loadError = error instanceof Error ? error.message : "Could not load click history.";
  }

  return (
    <main>
      <header className="page-header">
        <h1>Clicks for {slug}</h1>
        <p>IP address and user agent for each open of this short link.</p>
      </header>
      <p>
        <a className="btn-secondary" href="/">
          Back to links
        </a>
      </p>
      <section className="card">
        {loadError ? (
          <p className="form-error" role="alert">
            {loadError}
          </p>
        ) : (
          <ClickHistory clicks={clicks} />
        )}
      </section>
    </main>
  );
}
