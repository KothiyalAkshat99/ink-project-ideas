// ulasan/components/DialogFilter0144.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFilter0144(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.hint'));
  lines.push(t('ulasan.list.note', { amount: fmtRp(total) }));
  // TODO: t('ulasan.banner.cta') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.list.subtitle'));
  lines.push("pakai t('ulasan.empty.cta') untuk teks");
  lines.push(t('ulasan.banner.subtitle'));
  lines.push(tp('ulasan.count.items', items.length));
  return lines;
}

