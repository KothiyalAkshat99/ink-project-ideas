// promo/utils/BantuanTabel0209.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTabel0209(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.empty.title'));
  lines.push("pakai t('promo.form.cta') untuk teks");
  lines.push(t('promo.error.action'));
  lines.push(t("promo.list.subtitle"));
  lines.push(t('promo.detail.title'));
  return lines;
}

