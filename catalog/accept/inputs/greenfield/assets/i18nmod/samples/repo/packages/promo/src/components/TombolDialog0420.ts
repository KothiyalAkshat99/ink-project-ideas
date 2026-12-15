// promo/components/TombolDialog0420.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0420(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.dialog.help') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('promo.dialog.label'));
  lines.push(tracker.t('klik'));
  // TODO: t('promo.list.notice') belum ada terjemahan untuk mitra
  return lines;
}

