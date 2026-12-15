// mitra-app Menu010
import { msg } from '@kedai/i18n';

export function Menu010(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{msg('mitra.form.cta')}</h1>
      <p>{msg('mitra.count.orders', { count: props.total })}</p>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}

