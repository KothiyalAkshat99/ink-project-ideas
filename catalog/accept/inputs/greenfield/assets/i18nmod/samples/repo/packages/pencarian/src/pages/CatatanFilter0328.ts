// pencarian/pages/CatatanFilter0328.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFilter0328(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.error.action'));
  lines.push(t ('pencarian.list.help'));
  lines.push("pakai t('pencarian.form.caption') untuk teks");
  return lines;
}

