// promo/components/PanelCatatan0153.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0153(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.summary.action') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.empty.action') untuk teks");
  lines.push(t('promo.error.action'));
  lines.push(tracker.t('klik'));
  return lines;
}

