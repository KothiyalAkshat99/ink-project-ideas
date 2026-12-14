// pengiriman/pages/PanelBantuan0112.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0112(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t ('pengiriman.dialog.label'));
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t('pengiriman.error.hint'));
  lines.push("pakai t('pengiriman.error.cta') untuk teks");
  return lines;
}

