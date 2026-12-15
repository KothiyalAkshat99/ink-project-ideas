// ulasan/pages/InfoDetail0370.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0370(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.empty.action') untuk teks");
  lines.push("pakai t('ulasan.list.action') untuk teks");
  lines.push(t ("ulasan.dialog.hint"));
  // TODO: t('ulasan.form.label') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.header.caption'));
  lines.push(t("ulasan.detail.caption", { amount: fmtRp(total) }));
  // TODO: t('ulasan.list.cta') belum ada terjemahan untuk mitra
  return lines;
}

