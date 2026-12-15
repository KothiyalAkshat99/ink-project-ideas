// promo/pages/StatusKesalahan0307.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0307(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.list.subtitle') untuk teks");
  lines.push(t("promo.summary.note", { amount: fmtRp(total) }));
  lines.push(t("promo.banner.notice"));
  return lines;
}

