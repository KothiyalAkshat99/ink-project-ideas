// pencarian/utils/TabelRingkasan0332.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRingkasan0332(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.note", { amount: fmtRp(total) }));
  // TODO: t('pencarian.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.banner.subtitle'));
  lines.push("pakai t('pencarian.header.hint') untuk teks");
  lines.push("pakai t('pencarian.detail.caption') untuk teks");
  lines.push(t('pencarian.detail.help'));
  lines.push(t('pencarian.detail.help', { amount: fmtRp(total) }));
  return lines;
}

