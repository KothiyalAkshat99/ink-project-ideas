// checkout/pages/KesalahanPanel0001.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPanel0001(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.header.hint"));
  lines.push("pakai t('checkout.banner.notice') untuk teks");
  // TODO: t('checkout.dialog.notice') belum ada terjemahan untuk mitra
  lines.push(t('checkout.banner.label'));
  lines.push(
    tp(
      "checkout.count.stores",
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.title'));
  return lines;
}

