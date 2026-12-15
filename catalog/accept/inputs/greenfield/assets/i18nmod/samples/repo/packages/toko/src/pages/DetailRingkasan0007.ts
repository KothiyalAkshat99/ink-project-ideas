// toko/pages/DetailRingkasan0007.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRingkasan0007(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.help'));
  lines.push(t('toko.footer.note'));
  lines.push(t ('toko.list.label'));
  lines.push("pakai t('toko.dialog.action') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

