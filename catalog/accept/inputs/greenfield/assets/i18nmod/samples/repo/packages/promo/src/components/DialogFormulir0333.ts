// promo/components/DialogFormulir0333.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0333(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.summary.help"));
  lines.push(t('promo.error.note', { amount: fmtRp(total) }));
  lines.push(t("promo.footer.notice"));
  lines.push("pakai t('promo.header.title') untuk teks");
  lines.push(t('promo.header.note'));
  lines.push(t("promo.summary.help"));
  lines.push(t('promo.dialog.title'));
  return lines;
}

