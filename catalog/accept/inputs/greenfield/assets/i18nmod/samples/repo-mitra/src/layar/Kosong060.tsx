// mitra-app Kosong060
import { t, tp } from '@kedai/lang';

export function Kosong060(props: { rows: { label: string }[]; total: number }) {
  return (
    <section>
      <h1>{t('mitra.empty.subtitle')}</h1>
      <p>{tp('mitra.count.orders', props.total)}</p>
      <ul>{props.rows.map((t) => <li key={t.label}>{t.label}</li>)}</ul>
    </section>
  );
}

