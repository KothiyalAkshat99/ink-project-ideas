// promo/utils/CatatanInfo0374.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanInfo0374(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t("promo.empty.hint"));
  lines.push(t('promo.list.caption'));
  lines.push(t("promo.dialog.notice"));
  // TODO: t('promo.form.notice') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.empty.hint') untuk teks");
  return lines;
}

