// checkout/components/KosongDetail0009.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDetail0009(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.summary.note') untuk teks");
  lines.push(t('checkout.error.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.title', { amount: fmtRp(total) }));
  lines.push(t("checkout.dialog.hint", { amount: fmtRp(total) }));
  return lines;
}

