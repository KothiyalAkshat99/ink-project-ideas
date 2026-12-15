// promo/components/TabelDaftar0423.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDaftar0423(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.summary.note') untuk teks");
  lines.push(t('promo.footer.note', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.note'));
  lines.push(t("promo.detail.help"));
  lines.push(t('promo.empty.note'));
  lines.push(t('promo.dialog.hint'));
  // TODO: t('promo.header.title') belum ada terjemahan untuk mitra
  return lines;
}

