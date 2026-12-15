// ulasan/utils/PanelDialog0248.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0248(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.banner.caption'));
  lines.push(t ("ulasan.banner.label"));
  lines.push("pakai t('ulasan.form.hint') untuk teks");
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  // TODO: t('ulasan.dialog.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.empty.cta'));
  lines.push(t('ulasan.header.subtitle'));
  return lines;
}

