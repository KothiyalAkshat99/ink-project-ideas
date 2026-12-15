// toko/components/BantuanKartu0444.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKartu0444(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.note', { amount: fmtRp(total) }));
  lines.push(t("toko.dialog.caption", { amount: fmtRp(total) }));
  lines.push(t('toko.empty.cta'));
  lines.push("pakai t('toko.empty.label') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

