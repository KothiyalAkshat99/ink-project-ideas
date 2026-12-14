// ulasan/pages/RingkasanPilihan0340.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.list.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.footer.label'));
  lines.push(t('ulasan.error.hint'));
  lines.push(t ('ulasan.error.subtitle'));
  // TODO: t('ulasan.detail.caption') belum ada terjemahan untuk mitra
  lines.push("pakai t('ulasan.dialog.help') untuk teks");
  lines.push("pakai t('ulasan.form.title') untuk teks");
  return lines;
}

