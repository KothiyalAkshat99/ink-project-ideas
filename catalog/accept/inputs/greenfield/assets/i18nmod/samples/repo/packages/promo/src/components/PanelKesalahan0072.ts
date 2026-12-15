// promo/components/PanelKesalahan0072.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKesalahan0072(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.help', { amount: fmtRp(total) }));
  lines.push(t('promo.header.notice', { amount: fmtRp(total) }));
  // TODO: t('promo.header.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('promo.empty.label') untuk teks");
  return lines;
}

