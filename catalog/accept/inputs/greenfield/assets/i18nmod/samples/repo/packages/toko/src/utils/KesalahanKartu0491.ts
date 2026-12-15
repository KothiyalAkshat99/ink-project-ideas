// toko/utils/KesalahanKartu0491.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKartu0491(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.caption'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.summary.notice'));
  lines.push("pakai t('toko.form.action') untuk teks");
  return lines;
}

