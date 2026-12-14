// pencarian/pages/PanelStatus0478.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelStatus0478(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.subtitle'));
  lines.push(t('pencarian.empty.action'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pencarian.detail.action') untuk teks");
  lines.push("pakai t('pencarian.summary.title') untuk teks");
  lines.push(tp('pencarian.count.vouchers', items.length));
  return lines;
}

