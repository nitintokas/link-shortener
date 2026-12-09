import type { LinkRecord } from "./links";

export function LinkList({ links }: { links: LinkRecord[] }) {
  if (links.length === 0) {
    return <p>No links yet.</p>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Short link</th>
            <th>Long URL</th>
            <th>Clicks</th>
            <th>Last clicked</th>
          </tr>
        </thead>
        <tbody>
          {links.map((link) => (
            <tr key={link.slug}>
              <td>
                <a href={`/links/${link.slug}`}>{link.short_url}</a>
              </td>
              <td>{link.long_url}</td>
              <td>{link.click_count}</td>
              <td>{link.last_clicked_at ?? "Not yet clicked"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
