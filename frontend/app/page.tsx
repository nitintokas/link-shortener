import { CreateLinkForm } from "./create-link-form";
import { LinkList } from "./link-list";
import { listLinks, type LinkRecord } from "./links";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  let links: LinkRecord[] = [];
  let loadError: string | null = null;
  try {
    links = await listLinks();
  } catch (error) {
    loadError = error instanceof Error ? error.message : "Could not load links.";
  }

  return (
    <main>
      <header className="page-header">
        <h1>URL shortener</h1>
        <p>Paste a long URL and keep the short link.</p>
      </header>
      <section className="card">
        <h2>Create a short link</h2>
        <CreateLinkForm />
      </section>
      <section className="card">
        <h2>Links</h2>
        {loadError ? (
          <p className="form-error" role="alert">
            {loadError}
          </p>
        ) : (
          <LinkList links={links} />
        )}
      </section>
    </main>
  );
}
