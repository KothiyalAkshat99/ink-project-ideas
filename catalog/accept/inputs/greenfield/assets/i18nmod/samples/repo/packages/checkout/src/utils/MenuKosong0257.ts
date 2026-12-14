// checkout/utils/MenuKosong0257.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKosong0257(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.header.help') untuk teks");
  lines.push(t("checkout.dialog.action"));
  // TODO: t('checkout.detail.notice') belum ada terjemahan untuk mitra
  return lines;
}

