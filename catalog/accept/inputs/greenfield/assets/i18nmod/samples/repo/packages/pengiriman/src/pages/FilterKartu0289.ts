// pengiriman/pages/FilterKartu0289.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKartu0289(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.caption'));
  // TODO: t('pengiriman.summary.label') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.form.help'));
  lines.push(t('pengiriman.header.hint'));
  lines.push("pakai t('pengiriman.error.cta') untuk teks");
  lines.push(t("pengiriman.error.label"));
  lines.push(t('pengiriman.empty.action', { amount: fmtRp(total) }));
  return lines;
}

