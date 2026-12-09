import type { ClickRecord } from "./links";

export function ClickHistory({ clicks }: { clicks: ClickRecord[] }) {
  if (clicks.length === 0) {
    return <p>No clicks yet.</p>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>IP address</th>
            <th>User agent</th>
          </tr>
        </thead>
        <tbody>
          {clicks.map((click, index) => (
            <tr key={`${click.ip_address}-${click.user_agent}-${index}`}>
              <td>{click.ip_address}</td>
              <td>{click.user_agent}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
