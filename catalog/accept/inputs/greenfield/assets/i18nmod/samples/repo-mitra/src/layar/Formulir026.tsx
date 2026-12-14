// mitra-app Formulir026
import { t as tr } from '@kedai/lang';

export function Formulir026(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.banner.notice')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}

