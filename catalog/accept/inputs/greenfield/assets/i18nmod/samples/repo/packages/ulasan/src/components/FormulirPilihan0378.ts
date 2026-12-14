// ulasan/components/FormulirPilihan0378.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0378(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.help'));
  lines.push(t ("ulasan.footer.notice"));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.list.cta'));
  lines.push("pakai t('ulasan.header.label') untuk teks");
  return lines;
}

