// pencarian/utils/KesalahanTombol0458.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanTombol0458(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.cta"));
  lines.push(t('pencarian.detail.subtitle'));
  lines.push(t('pencarian.banner.notice'));
  lines.push("pakai t('pencarian.list.label') untuk teks");
  lines.push("pakai t('pencarian.form.cta') untuk teks");
  return lines;
}

