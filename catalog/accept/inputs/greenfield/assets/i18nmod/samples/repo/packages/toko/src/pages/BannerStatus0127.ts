// toko/pages/BannerStatus0127.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerStatus0127(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.dialog.action') untuk teks");
  lines.push("pakai t('toko.form.caption') untuk teks");
  // TODO: t('toko.detail.caption') belum ada terjemahan untuk mitra
  // TODO: t('toko.form.hint') belum ada terjemahan untuk mitra
  lines.push(t("toko.banner.cta"));
  lines.push(t('toko.error.notice', { amount: fmtRp(total) }));
  return lines;
}

