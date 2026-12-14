// pengiriman/components/TabelCatatan0228.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelCatatan0228(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.empty.notice') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.note'));
  lines.push(t("pengiriman.error.action"));
  return lines;
}

