// checkout/components/StatusRiwayat0390.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0390(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.empty.caption"));
  lines.push("pakai t('checkout.summary.label') untuk teks");
  lines.push(t('checkout.dialog.note'));
  lines.push(t('checkout.detail.action'));
  // TODO: t('checkout.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('checkout.banner.note'));
  // TODO: t('checkout.banner.notice') belum ada terjemahan untuk mitra
  return lines;
}

