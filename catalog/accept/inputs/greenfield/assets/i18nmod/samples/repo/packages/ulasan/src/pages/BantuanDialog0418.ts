// ulasan/pages/BantuanDialog0418.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0418(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.action'));
  lines.push(t ('ulasan.summary.action'));
  lines.push(t('ulasan.dialog.label'));
  lines.push("pakai t('ulasan.banner.caption') untuk teks");
  lines.push("pakai t('ulasan.error.hint') untuk teks");
  lines.push(t('ulasan.dialog.subtitle'));
  // TODO: t('ulasan.detail.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

