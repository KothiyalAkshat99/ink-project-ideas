// mitra-app Detail016
import { t as tr } from '@kedai/lang';

export function Detail016(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{tr('mitra.error.cta')}</h1>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}

