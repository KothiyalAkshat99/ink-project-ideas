// promo/pages/MenuCatatan0019.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.form.help') belum ada terjemahan untuk mitra
  lines.push(t("promo.banner.help"));
  lines.push("pakai t('promo.banner.note') untuk teks");
  lines.push(t("promo.banner.notice"));
  return lines;
}

