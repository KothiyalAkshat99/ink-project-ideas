// pengiriman/components/StatusBanner0477.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBanner0477(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.empty.title') untuk teks");
  lines.push(t("pengiriman.list.hint"));
  lines.push(t('pengiriman.list.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.action', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.form.cta"));
  lines.push(t('pengiriman.error.notice'));
  lines.push(t('pengiriman.summary.action'));
  return lines;
}

