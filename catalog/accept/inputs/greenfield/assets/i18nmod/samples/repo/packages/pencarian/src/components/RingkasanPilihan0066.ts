// pencarian/components/RingkasanPilihan0066.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0066(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.cta'));
  lines.push(t('pencarian.form.note'));
  lines.push(t('pencarian.list.help'));
  lines.push("pakai t('pencarian.summary.subtitle') untuk teks");
  return lines;
}

