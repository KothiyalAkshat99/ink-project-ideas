// pencarian/components/RingkasanDaftar0219.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDaftar0219(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.cta', { amount: fmtRp(total) }));
  // TODO: t('pencarian.header.cta') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.dialog.title'));
  lines.push(t('pencarian.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.subtitle'));
  return lines;
}

