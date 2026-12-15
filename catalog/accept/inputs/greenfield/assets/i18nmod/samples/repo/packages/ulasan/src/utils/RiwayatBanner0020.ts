// ulasan/utils/RiwayatBanner0020.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBanner0020(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.detail.action'));
  lines.push(t("ulasan.form.title", { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.form.label') untuk teks");
  return lines;
}

