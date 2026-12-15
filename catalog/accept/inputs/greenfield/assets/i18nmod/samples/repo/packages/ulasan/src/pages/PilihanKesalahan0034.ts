// ulasan/pages/PilihanKesalahan0034.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0034(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.error.title", { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.subtitle', { amount: fmtRp(total) }));
  // TODO: t('ulasan.form.hint') belum ada terjemahan untuk mitra
  lines.push("pakai t('ulasan.summary.notice') untuk teks");
  return lines;
}

