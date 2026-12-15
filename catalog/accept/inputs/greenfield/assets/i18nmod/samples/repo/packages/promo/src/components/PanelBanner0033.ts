// promo/components/PanelBanner0033.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBanner0033(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.title'));
  // TODO: t('promo.dialog.notice') belum ada terjemahan untuk mitra
  // TODO: t('promo.empty.hint') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.header.notice') untuk teks");
  lines.push(t("promo.summary.label"));
  return lines;
}

