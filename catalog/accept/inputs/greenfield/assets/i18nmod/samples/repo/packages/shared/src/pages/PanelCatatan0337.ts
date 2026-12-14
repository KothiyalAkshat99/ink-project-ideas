// shared/pages/PanelCatatan0337.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0337(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.summary.subtitle'));
  lines.push("pakai t('shared.list.cta') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t("shared.detail.action"));
  lines.push(tp('shared.count.items', items.length));
  lines.push(t('shared.error.action', { amount: fmtRp(total) }));
  lines.push(t('shared.detail.action', { amount: fmtRp(total) }));
  return lines;
}

